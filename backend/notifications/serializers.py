"""Sérialiseurs pour l'application Notifications dans l'API Ninja."""
from ninja import Schema
from typing import Optional, List
from datetime import datetime
from .models import NotificationTemplate, Notification
from users.models import User
from reservations.models import Reservation
from concessions.models import Concession
from billing.models import Invoice


class NotificationTemplateSchema(Schema):
    """Schéma pour le template de notification."""
    id: int
    name: str
    notification_type: str
    subject: Optional[str] = None
    body: str
    is_active: bool
    language: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class NotificationTemplateCreateSchema(Schema):
    """Schéma pour la création d'un template de notification."""
    name: str
    notification_type: str
    subject: Optional[str] = None
    body: str
    is_active: bool = True
    language: str = 'fr'


class NotificationTemplateUpdateSchema(Schema):
    """Schéma pour la mise à jour d'un template de notification."""
    name: Optional[str] = None
    notification_type: Optional[str] = None
    eobject: Optional[str] = None
    body: Optional[str] = None
    is_active: Optional[bool] = None
    language: Optional[str] = None


class NotificationSchema(Schema):
    """Schéma pour la représentation d'une notification dans l'API."""
    id: int
    recipient: int  # ID de l'utilisateur destinataire
    template: Optional[int] = None  # ID du template utilisé
    related_reservation: Optional[int] = None  # ID de la réservation liée
    related_concession: Optional[int] = None   # ID de la concession liée
    related_invoice: Optional[int] = None      # ID de la facture liée
    sender: Optional[int] = None               # ID de l'expéditeur
    subject: str
    body: str
    notification_type: str
    priority: str
    status: str
    scheduled_for: Optional[datetime] = None
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    recipient_address: Optional[str] = None
    sender_address: Optional[str] = None
    external_id: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class NotificationCreateSchema(Schema):
    """Schéma pour la création d'une notification."""
    recipient_id: int
    template_id: Optional[int] = None
    related_reservation_id: Optional[int] = None
    related_concession_id: Optional[int] = None
    related_invoice_id: Optional[int] = None
    sender_id: Optional[int] = None
    subject: str
    body: str
    notification_type: str
    priority: str = 'medium'
    scheduled_for: Optional[datetime] = None
    recipient_address: Optional[str] = None
    sender_address: Optional[str] = None
    # Note: external_id et error_message sont généralement remplis par le système


class NotificationUpdateSchema(Schema):
    """Schéma pour la mise à jour d'une notification."""
    recipient_id: Optional[int] = None
    template_id: Optional[int] = None
    related_reservation_id: Optional[int] = None
    related_concession_id: Optional[int] = None
    related_invoice_id: Optional[int] = None
    sender_id: Optional[int] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    notification_type: Optional[str] = None
    priority: Optional[str] = None
    scheduled_for: Optional[datetime] = None
    status: Optional[str] = None
    recipient_address: Optional[str] = None
    sender_address: Optional[str] = None
    external_id: Optional[str] = None
    error_message: Optional[str] = None


class NotificationStatusUpdateSchema(Schema):
    """Schéma pour la mise à jour du statut d'une notification."""
    status: str
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    failed_at: Optional[datetime] = None
    error_message: Optional[str] = None


class NotificationBulkCreateSchema(Schema):
    """Schéma pour la création groupée de notifications."""
    notifications: List[NotificationCreateSchema]


class NotificationStatsResponse(Schema):
    """Schéma pour les statistiques de notifications."""
    total_notifications: int
    by_status: dict
    by_type: dict
    by_priority: dict
    sent_today: int
    failed_today: int
    pending_count: int