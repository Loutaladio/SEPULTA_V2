"""Points de terminaison API pour l'application Concessions."""
from typing import List, Optional
from ninja import Router
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone
from django.db.models import Q

from .models import ConcessionType, Concession
from .serializers import (
    ConcessionTypeSchema,
    ConcessionSchema,
    ConcessionCreateSchema,
    ConcessionUpdateSchema,
    ConcessionRenewSchema,
    ConcessionPaymentSchema,
    ConcessionTransferSchema
)
from plots.models import Plot
from users.models import User

# Router pour les concessions
concession_router = Router(tags=['concessions'])

# Router pour les types de concessions
concession_type_router = Router(tags=['concession-types'])


# Endpoints pour les types de concessions
@concession_type_router.get("", response=list[ConcessionTypeSchema])
def list_concession_types(request):
    """Lister tous les types de concessions actifs."""
    return list(ConcessionType.objects.filter(is_active=True))


@concession_type_router.get("/{type_id}", response={200: ConcessionTypeSchema, 404: dict})
def get_concession_type(request, type_id: int):
    """Récupérer un type de concession spécifique par ID."""
    try:
        concession_type = ConcessionType.objects.get(id=type_id)
        return 200, concession_type
    except ConcessionType.DoesNotExist:
        return 404, {"message": "Type de concession non trouvé"}


@concession_type_router.post("", response={201: ConcessionTypeSchema, 400: dict})
def create_concession_type(request, payload: ConcessionTypeSchema):
    """Créer un nouveau type de concession."""
    try:
        concession_type = ConcessionType.objects.create(**payload.dict())
        return 201, concession_type
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création: {str(e)}"}


@concession_type_router.put("/{type_id}", response={200: ConcessionTypeSchema, 400: dict, 404: dict})
def update_concession_type(request, type_id: int, payload: ConcessionTypeSchema):
    """Mettre à jour un type de concession existant."""
    try:
        concession_type = ConcessionType.objects.get(id=type_id)
        for attr, value in payload.dict(exclude_unset=True).items():
            setattr(concession_type, attr, value)
        concession_type.save()
        return 200, concession_type
    except ConcessionType.DoesNotExist:
        return 404, {"message": "Type de concession non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@concession_type_router.delete("/{type_id}", response={204: None, 404: dict})
def delete_concession_type(request, type_id: int):
    """Supprimer un type de concession."""
    try:
        concession_type = ConcessionType.objects.get(id=type_id)
        concession_type.delete()
        return 204, None
    except ConcessionType.DoesNotExist:
        return 404, {"message": "Type de concession non trouvé"}


# Endpoints pour les concessions
@concession_router.get("", response=list[ConcessionSchema])
def list_concessions(
    request,
    status: Optional[str] = None,
    payment_status: Optional[str] = None,
    concession_type_id: Optional[int] = None,
    owner_id: Optional[int] = None,
    needs_renewal: Optional[bool] = None
):
    """
    Lister les concessions avec filtres optionnels.

    Paramètres de query:
    - status: Filtrer par statut (active, expirée, etc.)
    - payment_status: Filtrer par statut de paiement
    - concession_type_id: Filtrer par type de concession
    - owner_id: Filtrer par propriétaire
    - needs_renewal: Filtrer par besoin de renouvellement (True/False)
    """
    queryset = Concession.objects.select_related(
        'plot', 'concession_type', 'owner'
    ).prefetch_related('co_owners').all()

    if status:
        queryset = queryset.filter(status=status)
    if payment_status:
        queryset = queryset.filter(payment_status=payment_status)
    if concession_type_id:
        queryset = queryset.filter(concession_type_id=concession_type_id)
    if owner_id:
        queryset = queryset.filter(owner_id=owner_id)
    if needs_renewal is not None:
        if needs_renewal:
            queryset = queryset.extra(
                where=["end_date IS NOT NULL AND end_date <= DATE_ADD(CURDATE(), INTERVAL 1 YEAR)"]
            )
        else:
            queryset = queryset.exclude(
                extra(
                    where=["end_date IS NOT NULL AND end_date <= DATE_ADD(CURDATE(), INTERVAL 1 YEAR)"]
                )
            )

    return list(queryset)


@concession_router.get("/{concession_id}", response={200: ConcessionSchema, 404: dict})
def get_concession(request, concession_id: int):
    """Récupérer une concession spécifique par ID."""
    try:
        concession = Concession.objects.select_related(
            'plot', 'concession_type', 'owner'
        ).prefetch_related('co_owners').get(id=concession_id)
        return 200, concession
    except Concession.DoesNotExist:
        return 404, {"message": "Concession non trouvée"}


@concession_router.post("", response={201: ConcessionSchema, 400: dict})
def create_concession(request, payload: ConcessionCreateSchema):
    """Créer une nouvelle concession."""
    try:
        with transaction.atomic():
            # Vérifier que la parcelle existe
            plot = get_object_or_404(Plot, id=payload.plot_id)

            # Vérifier que le type de concession existe
            concession_type = get_object_or_404(ConcessionType, id=payload.concession_type_id)

            # Vérifier que le propriétaire existe
            owner = get_object_or_404(User, id=payload.owner_id)

            # Vérifier que les co-titulaires existent (si fournis)
            co_owners = []
            if payload.co_owner_ids:
                co_owners = list(User.objects.filter(id__in=payload.co_owner_ids))
                if len(co_owners) != len(payload.co_owner_ids):
                    return 400, {"message": "Un ou plusieurs co-titulaires spécifiés n'existent pas"}

            # Définir la date de début si non fournie (aujourd'hui)
            start_date = payload.start_date or timezone.now().date()

            # Créer la concession
            concession = Concession.objects.create(
                plot=plot,
                concession_type=concession_type,
                owner=owner,
                start_date=start_date,
                special_conditions=payload.special_conditions,
                notes=payload.notes
            )

            # Ajouter les co-titulaires
            if co_owners:
                concession.co_owners.set(co_owners)

            return 201, concession
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création de la concession: {str(e)}"}


@concession_router.put("/{concession_id}", response={200: ConcessionSchema, 400: dict, 404: dict})
def update_concession(request, concession_id: int, payload: ConcessionUpdateSchema):
    """Mettre à jour une concession existante."""
    try:
        concession = Concession.objects.get(id=concession_id)

        # Mettre à jour les champs fournis
        update_data = payload.dict(exclude_unset=True)

        # Gérer les relations spéciales
        if 'concession_type_id' in update_data:
            concession.concession_type_id = update_data.pop('concession_type_id')
        if 'owner_id' in update_data:
            concession.owner_id = update_data.pop('owner_id')
        if 'co_owner_ids' in update_data:
            co_owner_ids = update_data.pop('co_owner_ids')
            # Les co-owners seront mis à jour après la sauvegarde de l'instance principale

        # Mettre à jour les attributs standards
        for attr, value in update_data.items():
            setattr(concession, attr, value)

        concession.save()

        # Mettre à jour les co-titulaires si fournis
        if 'co_owner_ids' in locals():
            if co_owner_ids is not None:
                co_owners = list(User.objects.filter(id__in=co_owner_ids))
                concession.co_owners.set(co_owners)

        return 200, concession
    except Concession.DoesNotExist:
        return 404, {"message": "Concession non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@concession_router.post("/{concession_id}/renew", response={200: dict, 400: dict, 404: dict})
def renew_concession(request, concession_id: int, payload: ConcessionRenewSchema):
    """Renouveler une concession."""
    try:
        concession = Concession.objects.get(id=concession_id)

        # Vérifier que la concession peut être renouvelée
        if concession.status not in ['active', 'expired']:
            return 400, {"message": "Seules les concessions actives ou expirées peuvent être renouvelées"}

        # Vérifier que c'est bien une concession temporaire (pas perpétuelle)
        if concession.concession_type.duration_years is None:
            return 400, {"message": "Les concessions perpétuelles n'ont pas besoin de renouvellement"}

        # Mettre à jour la date de fin
        years_to_add = payload.years or concession.concession_type.duration_years
        if concession.end_date:
            # Ajouter des années à la date de fin existante
            from datetime import timedelta
            new_end_date = concession.end_date.replace(year=concession.end_date.year + years_to_add)
        else:
            # Calculer à partir de la date de début
            from datetime import timedelta
            new_end_date = concession.start_date.replace(year=concession.start_date.year + years_to_add)

        # Mettre à jour la concession
        concession.end_date = new_end_date
        concession.status = 'renewed'
        concession.renewal_date = timezone.now().date()
        if payload.payment_amount:
            concession.total_paid += payload.payment_amount
            # Recalculer le solde dû
            concession.balance_due = max(0, concession.total_due - concession.total_paid)
        if payload.notes:
            concession.notes = f"{concession.notes}\n\nRenouvellement du {timezone.now().date()}: {payload.notes}".strip()

        concession.save()

        return 200, {
            "message": "Concession renouvelée avec succès",
            "new_end_date": new_end_date.isoformat()
        }
    except Concession.DoesNotExist:
        return 404, {"message": "Concession non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors du renouvellement: {str(e)}"}


@concession_router.post("/{concession_id}/payment", response={200: dict, 400: dict, 404: dict})
def make_payment_on_concession(request, concession_id: int, payload: ConcessionPaymentSchema):
    """Effectuer un paiement sur une concession."""
    try:
        concession = Concession.objects.get(id=concession_id)

        # Valider le montant
        if payload.amount <= 0:
            return 400, {"message": "Le montant du paiement doit être positif"}

        # Ajouter le paiement
        concession.total_paid += payload.amount
        # Recalculer le solde dû
        concession.balance_due = max(0, concession.total_due - concession.total_paid)

        # Mettre à jour le statut de paiement
        if concession.balance_due == 0:
            concession.payment_status = 'paid'
        elif concession.total_paid > 0:
            concession.payment_status = 'partial'
        else:
            concession.payment_status = 'pending'

        if payload.notes:
            concession.notes = f"{concession.notes}\n\nPaiement du {timezone.now().date()}: {payload.amount} € - {payload.notes}".strip()

        concession.save()

        return 200, {
            "message": "Paiement enregistré avec succès",
            "new_balance": float(concession.balance_due),
            "payment_status": concession.payment_status
        }
    except Concession.DoesNotExist:
        return 404, {"message": "Concession non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors du paiement: {str(e)}"}


@concession_router.post("/{concession_id}/transfer", response={200: dict, 400: dict, 404: dict})
def transfer_concession_ownership(request, concession_id: int, payload: ConcessionTransferSchema):
    """Transférer la propriété d'une concession."""
    try:
        concession = Concession.objects.get(id=concession_id)

        # Vérifier que le nouveau propriétaire existe
        new_owner = get_object_or_404(User, id=payload.new_owner_id)

        # Empêcher le transfert à soi-même
        if new_owner.id == concession.owner.id:
            return 400, {"message": "Le nouveau propriétaire ne peut pas être le même que l'actuel"}

        # Stocker l'ancien propriétaire pour les notes
        old_owner = concession.owner

        # Effectuer le transfert
        concession.owner = new_owner
        if payload.notes:
            concession.notes = f"{concession.notes}\n\nTransfert de propriété du {timezone.now().date()}: " \
                              f"de {old_owner.get_full_name() or old_owner.username} " \
                              f"à {new_owner.get_full_name() or new_owner.username}. {payload.notes}".strip()
        else:
            concession.notes = f"{concession.notes}\n\nTransfert de propriété du {timezone.now().date()}: " \
                              f"de {old_owner.get_full_name() or old_owner.username} " \
                              f"à {new_owner.get_full_name() or new_owner.username}.".strip()

        concession.save()

        return 200, {
            "message": "Transfert de propriété effectué avec succès",
            "new_owner": new_owner.get_full_name() or new_owner.username
        }
    except Concession.DoesNotExist:
        return 404, {"message": "Concession non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors du transfert: {str(e)}"}


@concession_router.get("/stats/summary", response=dict)
def concession_summary(request):
    """Obtenir un résumé statistique des concessions."""
    total = Concession.objects.count()
    by_status = {}
    for status_choice in Concession.STATUS_CHOICES:
        status = status_choice[0]
        count = Concession.objects.filter(status=status).count()
        by_status[status] = count

    by_payment_status = {}
    for status_choice in Concession.PAYMENT_STATUS_CHOICES:
        status = status_choice[0]
        count = Concession.objects.filter(payment_status=status).count()
        by_payment_status[status] = count

    # Statistiques financières
    from django.db.models import Sum
    total_debt = Concession.objects.aggregate(Sum('balance_due'))['balance_due__sum'] or 0
    total_paid = Concession.objects.aggregate(Sum('total_paid'))['total_paid__sum'] or 0
    total_due = Concession.objects.aggregate(Sum=('initial_fee' + 'annual_fee' *
        (Coalesce(F('end_date'), timezone.now().date()) - F('start_date')).days / 365.25))['sum'] or 0

    # Concessions expirant bientôt (dans les 12 prochains mois)
    from datetime import timedelta
    soon_to_expire = Concession.objects.filter(
        end_date__isnull=False,
        end_date__lte=timezone.now().date() + timedelta(days=365),
        end_date__gte=timezone.now().date()
    ).count()

    # Concessions expirées
    expired_count = Concession.objects.filter(status='expired').count()

    return {
        "total_concessions": total,
        "by_status": by_status,
        "by_payment_status": by_payment_status,
        "total_outstanding_debt": float(total_debt),
        "total_paid": float(total_paid),
        "total_due_estimated": float(total_due),
        "soon_to_expire": soon_to_expire,
        "expired_count": expired_count
    }