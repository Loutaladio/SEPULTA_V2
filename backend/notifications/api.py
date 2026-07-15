"""Points de terminaison API pour l'application Notifications."""
from typing import List, Optional
from ninja import Router
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db import transaction

from .models import NotificationTemplate, Notification
from .serializers import (
    NotificationTemplateSchema,
    NotificationTemplateCreateSchema,
    NotificationTemplateUpdateSchema,
    NotificationSchema,
    NotificationCreateSchema,
    NotificationUpdateSchema,
    NotificationStatusUpdateSchema,
    NotificationBulkCreateSchema,
    NotificationStatsResponse
)
from users.models import User
from reservations.models import Reservation
from concessions.models import Concession
from billing.models import Invoice

# Router pour les templates de notifications
template_router = Router(tags=['templates-de-notification'])

# Router pour les notifications
notification_router = Router(tags=['notifications'])


# Endpoints pour les templates de notifications
@template_router.get("", response=list[NotificationTemplateSchema])
def list_notification_templates(request):
    """Lister tous les templates de notification actifs."""
    return list(NotificationTemplate.objects.filter(is_active=True))


@template_router.get("/{template_id}", response={200: NotificationTemplateSchema, 404: dict})
def get_notification_template(request, template_id: int):
    """Récupérer un template de notification spécifique par ID."""
    try:
        template = NotificationTemplate.objects.get(id=template_id)
        return 200, template
    except NotificationTemplate.DoesNotExist:
        return 404, {"message": "Template de notification non trouvé"}


@template_router.post("", response={201: NotificationTemplateSchema, 400: dict})
def create_notification_template(request, payload: NotificationTemplateCreateSchema):
    """Créer un nouveau template de notification."""
    try:
        template = NotificationTemplate.objects.create(**payload.dict())
        return 201, template
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création du template: {str(e)}"}


@template_router.put("/{template_id}", response={200: NotificationTemplateSchema, 400: dict, 404: dict})
def update_notification_template(request, template_id: int, payload: NotificationTemplateUpdateSchema):
    """Mettre à jour un template de notification existant."""
    try:
        template = NotificationTemplate.objects.get(id=template_id)
        for attr, value in payload.dict(exclude_unset=True).items():
            setattr(template, attr, value)
        template.save()
        return 200, template
    except NotificationTemplate.DoesNotExist:
        return 404, {"message": "Template de notification non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@template_router.delete("/{template_id}", response={204: None, 404: dict})
def delete_notification_template(request, template_id: int):
    """Supprimer un template de notification."""
    try:
        template = NotificationTemplate.objects.get(id=template_id)
        template.delete()
        return 204, None
    except NotificationTemplate.DoesNotExist:
        return 404, {"message": "Template de notification non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la suppression: {str(e)}"}


# Endpoints pour les notifications
@notification_router.get("", response=list[NotificationSchema])
def list_notifications(
    request,
    recipient_id: Optional[int] = None,
    status: Optional[str] = None,
    notification_type: Optional[str] = None,
    priority: Optional[str] = None,
    is_sent: Optional[bool] = None,
    is_delivered: Optional[bool] = None,
    is_failed: Optional[bool] = None
):
    """
    Lister les notifications avec filtres optionnels.

    Paramètres de query:
    - recipient_id: Filtrer par destinataire (ID utilisateur)
    - status: Filtrer par statut (en attente, envoyé, livré, échoué)
    - notification_type: Filtrer par type (email, sms, push, in_app)
    - priority: Filtrer par priorité (faible, moyenne, élevée, urgente)
    - is_sent: Filtrer par statut envoyé (True/False)
    - is_delivered: Filtrer par statut livré (True/False)
    - is_failed: Filtrer par statut échoué (True/False)
    """
    queryset = Notification.objects.select_related(
        'recipient', 'template', 'sender',
        'related_reservation', 'related_concession', 'related_invoice'
    ).all()

    if recipient_id:
        queryset = queryset.filter(recipient_id=recipient_id)
    if status:
        queryset = queryset.filter(status=status)
    if notification_type:
        queryset = queryset.filter(notification_type=notification_type)
    if priority:
        queryset = queryset.filter(priority=priority)
    if is_sent is not None:
        if is_sent:
            queryset = queryset.filter(status='sent')
        else:
            queryset = queryset.exclude(status='sent')
    if is_delivered is not None:
        if is_delivered:
            queryset = queryset.filter(status='delivered')
        else:
            queryset = queryset.exclude(status='delivered')
    if is_failed is not None:
        if is_failed:
            queryset = queryset.filter(status='failed')
        else:
            queryset = queryset.exclude(status='failed')

    return list(queryset)


@notification_router.get("/{notification_id}", response={200: NotificationSchema, 404: dict})
def get_notification(request, notification_id: int):
    """Récupérer une notification spécifique par ID."""
    try:
        notification = Notification.objects.select_related(
            'recipient', 'template', 'sender',
            'related_reservation', 'related_concession', 'related_invoice'
        ).get(id=notification_id)
        return 200, notification
    except Notification.DoesNotExist:
        return 404, {"message": "Notification non trouvée"}


@notification_router.post("", response={201: NotificationSchema, 400: dict})
def create_notification(request, payload: NotificationCreateSchema):
    """Créer une nouvelle notification."""
    try:
        with transaction.atomic():
            # Vérifier les références si fournies
            recipient = get_object_or_404(User, id=payload.recipient_id)
            template = get_object_or_404(NotificationTemplate, id=payload.template_id) if payload.template_id else None
            related_reservation = get_object_or_404(Reservation, id=payload.related_reservation_id) if payload.related_reservation_id else None
            related_concession = get_object_or_404(Concession, id=payload.related_concession_id) if payload.related_concession_id else None
            related_invoice = get_object_or_404(Invoice, id=payload.related_invoice_id) if payload.related_invoice_id else None
            sender = get_object_or_404(User, id=payload.sender_id) if payload.sender_id else None

            # Définir la date de programmation si non fournie
            scheduled_for = payload.scheduled_for or timezone.now()

            # Créer la notification
            notification = Notification.objects.create(
                recipient=recipient,
                template=template,
                related_reservation=related_reservation,
                related_concession=related_concession,
                related_invoice=related_invoice,
                sender=sender,
                subject=payload.subject,
                body=payload.body
            )
            return 200, notification
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création de la notification: {str(e)}"}


@notification_router.put("/{notification_id}", response={200: NotificationSchema, 400: dict, 404: dict})
def update_notification(request, notification_id: int, payload: NotificationUpdateSchema):
    """Mettre à jour une notification existante."""
    try:
        notification = Notification.objects.get(id=notification_id)

        # Mettre à jour les champs fournis (sauf les champs en lecture seule comme les dates)
        for attr, value in payload.dict(exclude_unset=True).items():
            # Ne pas mettre à jour les relations si la valeur est None et que l'objet existe déjà
            if attr in ['recipient_id', 'template_id', 'related_reservation_id',
                       'related_concession_id', 'related_invoice_id', 'sender_id']:
                if value is not None:
                    if attr == 'recipient_id':
                        notification.recipient = get_object_or_404(User, id=value)
                    elif attr == 'template_id':
                        if value is not None:
                            notification.template = get_object_or_404(NotificationTemplate, id=value)
                        else:
                            notification.template = None
                    elif attr == 'related_reservation_id':
                        if value is not None:
                            notification.related_reservation = get_object_or_404(Reservation, id=value)
                        else:
                            notification.related_reservation = None
                    elif attr == 'related_concession_id':
                        if value is not None:
                            notification.related_concession = get_object_or_404(Concession, id=value)
                        else:
                            notification.related_concession = None
                    elif attr == 'related_invoice_id':
                        if value is not None:
                            notification.related_invoice = get_object_or_404(Invoice, id=value)
                        else:
                            notification.related_invoice = None
                    elif attr == 'sender_id':
                        if value is not None:
                            notification.sender = get_object_or_404(User, id=value)
                        else:
                            nid = None
            else:
                setattr(notification, attr, value)

        notification.save()
        return 200, notification
    except Notification.DoesNotExist:
        return 404, {"message": "Notification non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@notification_router.delete("/{notification_id}", response={204: None, 404: dict})
def delete_notification(request, notification_id: int):
    """Supprimer une notification."""
    try:
        notification = Notification.objects.get(id=notification_id)
        # Seulement permettre la suppression des notifications en attente ou échouées
        if notification.status in ['sent', 'delivered']:
            return 400, {"message": "Impossible de supprimer une notification déjà envoyée ou livrée"}
        notification.delete()
        return 204, None
    except Notification.DoesNotExist:
        return 404, {"message": "Notification non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la suppression: {str(e)}"}


@notification_router.post("/{notification_id}/send", response={200: dict, 400: dict, 404: dict})
def send_notification(request, notification_id: int):
    """Envoyer une notification."""
    try:
        notification = Notification.objects.get(id=notification_id)

        # Vérifier que la notification peut être envoyée
        if notification.status not in ['pending', 'failed']:
            return 400, {"message": "Seules les notifications en attente ou ayant échoué peuvent être envoyées"}

        # Dans une implémentation réelle, ici on appellerait le service de notification approprié
        # Pour ce prototype, on simule juste l'envoi
        notification.mark_as_sent()

        return 200, {"message": "Notification envoyée avec succès", "sent_at": notification.sent_at.isoformat()}
    except Notification.DoesNotExist:
        return 404, {"message": "Notification non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de l'envoi de la notification: {str(e)}"}


@notification_router.post("/{notification_id}/cancel", response={200: dict, 400: dict, 404: dict})
def cancel_notification(request, notification_id: int):
    """Annuler une notification."""
    try:
        notification = Notification.objects.get(id=notification_id)

        # Vérifier que la notification peut être annulée
        if notification.status in ['sent', 'delivered']:
            return 400, {"message": "Impossible d'annuler une notification déjà envoyée ou livrée"}

        notification.status = 'cancelled'
        notification.save(update_fields=['status'])

        return 200, {"message": "Notification annulée avec succès"}
    except Notification.DoesNotExist:
        return 404, {"message": "Notification non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de l'annulation: {str(e)}"}


@notification_router.post("/bulk", response={200: dict, 400: dict})
def create_bulk_notifications(request, payload: NotificationBulkCreateSchema):
    """Créer plusieurs notifications en une seule requête."""
    try:
        with transaction.atomic():
            notifications_created = []
            for notification_data in payload.notifications:
                # Vérifier les références si fournies
                recipient = get_object_or_404(User, id=notification_data.recipient_id)
                template = get_object_or_404(NotificationTemplate, id=notification_data.template_id) if notification_data.template_id else None
                related_reservation = get_object_or_404(Reservation, id=notification_data.related_reservation_id) if notification_data.related_reservation_id else None
                related_concession = get_object_or_404(Concession, id=notification_data.related_concession_id) if notification_data.related_concession_id else None
                related_invoice = get_object_or_404(Invoice, id=notification_data.related_invoice_id) if notification_data.related_invoice_id else None
                sender = get_object_or_404(User, id=notification_data.sender_id) if notification_data.sender_id else None

                # Créer la notification
                notification = Notification.objects.create(
                    recipient=recipient,
                    template=template,
                    related_reservation=related_reservation,
                    related_concession=related_concession,
                    related_invoice=related_invoice,
                    sender=sender,
                    subject=notification_data.subject,
                    body=notification_data.body,
                    notification_type=notification_data.notification_type,
                    priority=notification_data.priority,
                    scheduled_for=notification_data.scheduled_for or timezone.now()
                )
                notifications_created.append(notification.id)

            return 200, {
                "message": f"{len(notifications_created)} notification(s) créée(s) avec succès",
                "notification_ids": notifications_created
            }
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création groupée de notifications: {str(e)}"}


@notification_router.get("/stats/summary", response=NotificationStatsResponse)
def notification_summary(request):
    """Obtenir un résumé statistique des notifications."""
    total_notifications = Notification.objects.count()

    # Répartition par statut
    by_status = {}
    for status_choice in Notification.STATUS_CHOICES:
        status = status_choice[0]
        count = Notification.objects.filter(status=status).count()
        by_status[status] = count

    # Répartition par type
    by_type = {}
    for type_choice in Notification.NOTIFICATION_TYPE:
        type_ = type_choice[0]
        count = Notification.objects.filter(notification_type=type_).count()
        by_type[type_] = count

    # Répartition par priorité
    by_priority = {}
    for priority_choice in Notification.PRIORITY_LEVELS:
        priority = priority_choice[0]
        count = Notification.objects.filter(priority=priority).count()
        by_priority[priority] = count

    # Statistiques temporelles
    today = timezone.now().date()
    sent_today = Notification.objects.filter(
        status='sent',
        sent_at__date=today
    ).count()
    failed_today = Notification.objects.filter(
        status='failed',
        failed_at__date=today
    ).count()
    pending_count = Notification.objects.filter(status='pending').count()

    return {
        "total_notifications": total_notifications,
        "by_status": by_status,
        "by_type": by_type,
        "by_priority": by_priority,
        "sent_today": sent_today,
        "failed_today": failed_today,
        "pending_count": pending_count
    }