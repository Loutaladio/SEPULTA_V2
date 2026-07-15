"""Points de terminaison API pour l'application Réservations."""
from typing import List, Optional
from ninja import Router
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.utils import timezone

from .models import Reservation, DeceasedPerson
from .serializers import (
    ReservationSchema,
    ReservationCreateSchema,
    ReservationUpdateSchema,
    DeceasedPersonSchema,
    DeceasedPersonCreateSchema,
    DeceasedPersonUpdateSchema,
    ReservationConfirmationSchema
)
from plots.models import Plot
from users.models import User

# Router pour les réservations
reservation_router = Router(tags=['reservations'])

# Router pour les personnes décédées
deceased_router = Router(tags=['deceased-persons'])


# Endpoints pour les personnes décédées
@deceased_router.get("", response=list[DeceasedPersonSchema])
def list_deceased_persons(request):
    """Lister toutes les personnes décédées."""
    return list(DeceasedPerson.objects.all())


@deceased_router.get("/{person_id}", response={200: DeceasedPersonSchema, 404: dict})
def get_deceased_person(request, person_id: int):
    """Récupérer une personne décédée spécifique par ID."""
    try:
        person = DeceasedPerson.objects.get(id=person_id)
        return 200, person
    except DeceasedPerson.DoesNotExist:
        return 404, {"message": "Personne décédée non trouvée"}


@deceased_router.post("", response={201: DeceasedPersonSchema, 400: dict})
def create_deceased_person(request, payload: DeceasedPersonCreateSchema):
    """Créer une nouvelle personne décédée."""
    try:
        person = DeceasedPerson.objects.create(**payload.dict())
        return 201, person
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création: {str(e)}"}


@deceased_router.put("/{person_id}", response={200: DeceasedPersonSchema, 400: dict, 404: dict})
def update_deceased_person(request, person_id: int, payload: DeceasedPersonUpdateSchema):
    """Mettre à jour une personne décédée existante."""
    try:
        person = DeceasedPerson.objects.get(id=person_id)
        for attr, value in payload.dict(exclude_unset=True).items():
            setattr(person, attr, value)
        person.save()
        return 200, person
    except DeceasedPerson.DoesNotExist:
        return 404, {"message": "Personne décédée non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@deceased_router.delete("/{person_id}", response={204: None, 404: dict})
def delete_deceased_person(request, person_id: int):
    """Supprimer une personne décédée."""
    try:
        person = DeceasedPerson.objects.get(id=person_id)
        person.delete()
        return 204, None
    except DeceasedPerson.DoesNotExist:
        return 404, {"message": "Personne décédée non trouvée"}


# Endpoints pour les réservations
@reservation_router.get("", response=list[ReservationSchema])
def list_reservations(
    request,
    status: Optional[str] = None,
    payment_status: Optional[str] = None,
    plot_id: Optional[int] = None,
    deceased_person_id: Optional[int] = None
):
    """
    Lister les réservations avec filtres optionnels.

    Paramètres de query:
    - status: Filtrer par statut (en attente, confirmé, etc.)
    - payment_status: Filtrer par statut de paiement
    - plot_id: Filtrer par parcelle
    - deceased_person_id: Filtrer par personne décédée
    """
    queryset = Reservation.objects.select_related(
        'plot', 'deceased_person', 'requested_by', 'validated_by'
    ).all()

    if status:
        queryset = queryset.filter(status=status)
    if payment_status:
        queryset = queryset.filter(payment_status=payment_status)
    if plot_id:
        queryset = queryset.filter(plot_id=plot_id)
    if deceased_person_id:
        queryset = queryset.filter(deceased_person_id=deceased_person_id)

    return list(queryset)


@reservation_router.get("/{reservation_id}", response={200: ReservationSchema, 404: dict})
def get_reservation(request, reservation_id: int):
    """Récupérer une réservation spécifique par ID."""
    try:
        reservation = Reservation.objects.select_related(
            'plot', 'deceased_person', 'requested_by', 'validated_by'
        ).get(id=reservation_id)
        return 200, reservation
    except Reservation.DoesNotExist:
        return 404, {"message": "Réservation non trouvée"}


@reservation_router.post("", response={201: ReservationSchema, 400: dict})
def create_reservation(request, payload: ReservationCreateSchema):
    """Créer une nouvelle réservation."""
    try:
        with transaction.atomic():
            # Vérifier que la parcelle existe et est disponible
            plot = get_object_or_404(Plot, id=payload.plot_id)
            if plot.status != 'available':
                return 400, {"message": "La parcelle n'est pas disponible pour une réservation"}

            # Vérifier que la personne décédée existe
            deceased_person = get_object_or_404(DeceasedPerson, id=payload.deceased_person_id)

            # Vérifier que l'utilisateur existe
            requested_by = get_object_or_404(User, id=payload.requested_by)

            # Créer la réservation
            reservation = Reservation.objects.create(
                plot=plot,
                deceased_person=deceased_person,
                requested_by=requested_by,
                start_date=payload.start_date,
                end_date=payload.end_date,
                total_amount=payload.total_amount,
                ceremony_type=payload.ceremony_type,
                special_requests=payload.special_requests,
                notes=payload.notes,
                status='pending'  # Statut initial
            )
            return 201, reservation
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création de la réservation: {str(e)}"}


@reservation_router.put("/{reservation_id}", response={200: ReservationSchema, 400: dict, 404: dict})
def update_reservation(request, reservation_id: int, payload: ReservationUpdateSchema):
    """Mettre à jour une réservation existante."""
    try:
        reservation = Reservation.objects.get(id=reservation_id)

        # Mettre à jour les champs fournis
        for attr, value in payload.dict(exclude_unset=True).items():
            setattr(reservation, attr, value)

        reservation.save()
        return 200, reservation
    except Reservation.DoesNotExist:
        return 404, {"message": "Réservation non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@reservation_router.delete("/{reservation_id}", response={204: None, 404: dict})
def delete_reservation(request, reservation_id: int):
    """Supprimer une réservation."""
    try:
        reservation = Reservation.objects.get(id=reservation_id)
        reservation.delete()
        return 204, None
    except Reservation.DoesNotExist:
        return 404, {"message": "Réservation non trouvée"}


@reservation_router.post("/confirm", response={200: dict, 400: dict, 404: dict})
def confirm_reservation(request, payload: ReservationConfirmationSchema):
    """Confirmer une réservation (validation admin)."""
    try:
        reservation = Reservation.objects.get(id=payload.reservation_id)
        validator = get_object_or_404(User, id=payload.validated_by)

        # Vérifier que la réservation peut être confirmée
        if reservation.status != 'pending':
            return 400, {"message": "Seules les réservations en attente peuvent être confirmées"}

        # Confirmer la réservation
        if reservation.confirm_reservation(validated_by=validator):
            return 200, {"message": "Réservation confirmée avec succès"}
        else:
            return 400, {"message": "Impossible de confirmer la réservation"}
    except Reservation.DoesNotExist:
        return 404, {"message": "Réservation non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la confirmation: {str(e)}"}


@reservation_router.post("/cancel", response={200: dict, 400: dict, 404: dict})
def cancel_reservation(request, reservation_id: int):
    """Annuler une réservation."""
    try:
        reservation = Reservation.objects.get(id=reservation_id)

        # Vérifier que la réservation peut être annulée
        if reservation.status in ['completed', 'cancelled']:
            return 400, {"message": "Cette réservation ne peut plus être annulée"}

        # Annuler la réservation
        if reservation.cancel_reservation():
            return 200, {"message": "Réservation annulée avec succès"}
        else:
            return 400, {"message": "Impossible d'annuler la réservation"}
    except Reservation.DoesNotExist:
        return 404, {"message": "Réservation non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de l'annulation: {str(e)}"}


@reservation_router.get("/stats/summary", response=dict)
def reservation_summary(request):
    """Obtenir un résumé statistique des réservations."""
    total = Reservation.objects.count()
    by_status = {}
    for status_choice in Reservation.STATUS_CHOICES:
        status = status_choice[0]
        count = Reservation.objects.filter(status=status).count()
        by_status[status] = count

    by_payment_status = {}
    for status_choice in Reservation.PAYMENT_STATUS_CHOICES:
        status = status_choice[0]
        count = Reservation.objects.filter(payment_status=status).count()
        by_payment_status[status] = count

    # Somme des montants
    from django.db.models import Sum
    total_amount = Reservation.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_paid = Reservation.objects.aggregate(Sum('deposit_paid'))['deposit_paid__sum'] or 0

    return {
        "total_reservations": total,
        "by_status": by_status,
        "by_payment_status": by_payment_status,
        "total_amount_value": float(total_amount),
        "total_paid_amount": float(total_paid),
        "outstanding_amount": float(total_amount - total_paid)
    }