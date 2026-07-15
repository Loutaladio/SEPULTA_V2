"""Sérialiseurs pour l'application Concessions dans l'API Ninja."""
from ninja import Schema
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal

from .models import ConcessionType, Concession
from plots.models import Plot
from users.models import User


class ConcessionTypeSchema(Schema):
    """Schéma pour le type de concession."""
    id: int
    name: str
    description: Optional[str] = None
    duration_years: Optional[int] = None  # None = perpétuel
    price: Optional[float] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ConcessionSchema(Schema):
    """Schéma pour la représentation d'une concession dans l'API."""
    id: int
    plot: int  # ID de la parcelle
    concession_type: int  # ID du type de concession
    owner: int  # ID du propriétaire
    co_owners: List[int] = []  # Liste des IDs des co-titulaires
    start_date: date
    end_date: Optional[date] = None
    renewal_date: Optional[date] = None
    status: str
    payment_status: str
    initial_fee: float
    annual_fee: Optional[float] = None
    total_paid: float
    balance_due: float
    special_conditions: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    days_until_expiry: Optional[int] = None
    needs_renewal: bool = False

    class Config:
        orm_mode = True


class ConcessionCreateSchema(Schema):
    """Schéma pour la création d'une concession."""
    plot_id: int
    concession_type_id: int
    owner_id: int
    co_owner_ids: List[int] = []
    start_date: Optional[date] = None
    special_conditions: Optional[str] = None
    notes: Optional[str] = None


class ConcessionUpdateSchema(Schema):
    """Schéma pour la mise à jour d'une concession."""
    concession_type_id: Optional[int] = None
    owner_id: Optional[int] = None
    co_owner_ids: Optional[List[int]] = None
    end_date: Optional[date] = None
    status: Optional[str] = None
    payment_status: Optional[str] = None
    initial_fee: Optional[float] = None
    annual_fee: Optional[float] = None
    special_conditions: Optional[str] = None
    notes: Optional[str] = None


class ConcessionRenewSchema(Schema):
    """Schéma pour le renouvellement d'une concession."""
    years: Optional[int] = None  # None = utiliser la durée par défaut du type
    payment_amount: Optional[float] = None
    notes: Optional[str] = None


class ConcessionPaymentSchema(Schema):
    """Schéma pour un paiement sur une concession."""
    amount: float
    notes: Optional[str] = None


class ConcessionTransferSchema(Schema):
    """Schéma pour le transfert de propriété d'une concession."""
    new_owner_id: int
    notes: Optional[str] = None