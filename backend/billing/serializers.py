"""Sérialiseurs pour l'application Facturation dans l'API Ninja."""
from ninja import Schema
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal

from .models import Invoice, Payment
from reservations.models import Reservation
from concessions.models import Concession
from users.models import User


class InvoiceSchema(Schema):
    """Schéma pour la représentation d'une facture dans l'API."""
    id: int
    invoice_number: str
    invoice_type: str
    issued_to: int  # ID de l'utilisateur destinataire
    reservation: Optional[int] = None  # ID de la réservation associée
    concession: Optional[int] = None   # ID de la concession associée
    issue_date: date
    due_date: date
    paid_date: Optional[date] = None
    status: str
    payment_method: Optional[str] = None
    payment_reference: Optional[str] = None
    subtotal: float
    tax_rate: float
    tax_amount: float
    total_amount: float
    amount_paid: float
    balance_due: float
    description: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class InvoiceCreateSchema(Schema):
    """Schéma pour la création d'une facture."""
    invoice_number: str
    invoice_type: str
    issued_to: int
    reservation_id: Optional[int] = None
    concession_id: Optional[int] = None
    issue_date: date
    due_date: date
    status: str = 'draft'
    payment_method: Optional[str] = None
    payment_reference: Optional[str] = None
    subtotal: float
    tax_rate: float
    description: Optional[str] = None
    notes: Optional[str] = None


class InvoiceUpdateSchema(Schema):
    """Schéma pour la mise à jour d'une facture."""
    invoice_number: Optional[str] = None
    invoice_type: Optional[str] = None
    issued_to: Optional[int] = None
    reservation_id: Optional[int] = None
    concession_id: Optional[int] = None
    issue_date: Optional[date] = None
    due_date: Optional[date] = None
    paid_date: Optional[date] = None
    status: Optional[str] = None
    payment_method: Optional[str] = None
    payment_reference: Optional[str] = None
    subtotal: Optional[float] = None
    tax_rate: Optional[float] = None
    discount_amount: Optional[float] = None
    description: Optional[str] = None
    notes: Optional[str] = None


class InvoicePaymentSchema(Schema):
    """Schéma pour le paiement d'une facture."""
    amount: float
    payment_method: str
    payment_reference: Optional[str] = None
    notes: Optional[str] = None


class PaymentSchema(Schema):
    """Schéma pour la représentation d'un paiement dans l'API."""
    id: int
    invoice: Optional[int] = None
    reservation: Optional[int] = None
    concession: Optional[int] = None
    made_by: int  # ID de l'utilisateur qui a effectué le paiement
    received_by: Optional[int] = None  # ID de l'utilisateur qui a reçu le paiement
    payment_date: datetime
    amount: float
    payment_type: str
    payment_method: str
    transaction_id: Optional[str] = None
    gateway_response: Optional[str] = None
    is_verified: bool
    description: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class PaymentCreateSchema(Schema):
    """Schéma pour la création d'un paiement."""
    invoice_id: Optional[int] = None
    reservation_id: Optional[int] = None
    concession_id: Optional[int] = None
    made_by: int
    received_by: Optional[int] = None
    payment_date: Optional[datetime] = None
    amount: float
    payment_type: str
    payment_method: str
    transaction_id: Optional[str] = None
    gateway_response: Optional[str] = None
    is_verified: bool = False
    description: Optional[str] = None
    notes: Optional[str] = None


class PaymentUpdateSchema(Schema):
    """Schéma pour la mise à jour d'un paiement."""
    invoice_id: Optional[int] = None
    reservation_id: Optional[int] = None
    concession_id: Optional[int] = None
    received_by: Optional[int] = None
    payment_date: Optional[datetime] = None
    amount: Optional[float] = None
    payment_type: Optional[str] = None
    payment_method: Optional[str] = None
    transaction_id: Optional[str] = None
    gateway_response: Optional[str] = None
    is_verified: Optional[bool] = None
    description: Optional[str] = None
    notes: Optional[str] = None


class InvoiceSummaryResponse(Schema):
    """Schéma pour le résumé des factures."""
    total_invoices: int
    by_status: dict
    by_type: dict
    total_amount: float
    total_paid: float
    total_outstanding: float
    overdue_count: int