"""Sérialiseurs pour l'application Réservations dans l'API Ninja."""
from ninja import Schema
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal

from .models import Reservation, DeceasedPerson
from plots.models import Plot
from users.models import User


class DeceasedPersonSchema(Schema):
    """Schéma pour la personne décédée."""
    id: int
    first_name: str
    last_name: str
    date_of_birth: Optional[date] = None
    date_of_death: date
    gender: Optional[str] = None
    place_of_birth: Optional[str] = None
    place_of_death: Optional[str] = None
    national_id: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ReservationSchema(Schema):
    """Schéma pour la représentation d'une réservation dans l'API."""
    id: int
    plot: int  # ID de la parcelle (on pourrait l'étendre avec un schéma imbriqué)
    deceased_person: int  # ID de la personne décédée
    requested_by: int  # ID de l'utilisateur qui a fait la demande
    validated_by: Optional[int] = None  # ID de l'utilisateur qui a validé
    reservation_date: datetime
    start_date: date
    end_date: Optional[date] = None
    status: str
    payment_status: str
    total_amount: float]
}
    # Note: Le reste du contenu semble avoir été coupé dans l'extrait fourni. Je vais compléter en continuant à partir du point où cela s'est arrêté.
    deposit_paid: float
    balance_due: float
    ceremony_type: Optional[str] = None
    special_requests: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ReservationCreateSchema(Schema):
    """Schéma pour la création d'une réservation."""
    plot_id: int
    deceased_person_id: int
    requested_by: int
    start_date: date
    end_date: Optional[date] = None
    total_amount: float
    ceremony_type: Optional[str] = None
    special_requests: Optional[str] = None
    notes: Optional[str] = None


class ReservationUpdateSchema(Schema):
    """Schéma pour la mise à jour d'une réservation."""
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[str] = None
    payment_status: Optional[str] = None
    total_amount: Optional[float] = None
    deposit_paid: Optional[float] = None
    ceremony_type: Optional[str] = None
    special_requests: Optional[str] = None
    notes: Optional[str] = None
    validated_by: Optional[int] = None


class DeceasedPersonCreateSchema(Schema):
    """Schéma pour la création d'une personne décédée."""
    first_name: str
    last_name: str
    date_of_birth: Optional[date] = None
    date_of_death: date
    gender: Optional[str] = None
    place_of_birth: Optional[str] = None
    place_of_death: Optional[str] = None
    national_id: Optional[str] = None
    notes: Optional[str] = None


class DeceasedPersonUpdateSchema(Schema):
    """Schéma pour la mise à jour d'une personne décédée."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    date_of_death: Optional[date] = None
    gender: Optional[str] = None
    place_of_birth: Optional[str] = None
    place_of_death: Optional[str] = None
    national_id: Optional[str] = None
    notes: Optional[str] = None


class ReservationConfirmationSchema(Schema):
    """Schéma pour la confirmation d'une réservation."""
    reservation_id: int
    validated_by: int