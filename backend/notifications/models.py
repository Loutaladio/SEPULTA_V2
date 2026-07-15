"""Modèles pour l'application Notifications."""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.validators import URLValidator

from users.models import User

User = get_user_model()


class NotificationTemplate(models.Model):
    """Modèle représentant un template de notification."""
    NOTIFICATION_TYPE = [
        ('email', _('Email')),
        ('sms', _('SMS')),
        ('push', _('Notification push')),
        ('in_app', _('Notification dans l\'application')),
    ]

    name = models.CharField(max_length=100, unique=True, verbose_name=_("Nom du template"))
    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPE,
        default='email',
        verbose_name=_("Type de notification")
    )
    subject = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("Objet")
    )
    body = models.TextField(verbose_name=_("Contenu"))
    is_active = models.BooleanField(default=True, verbose_name=_("Actif"))
    language = models.CharField(
        max_length=5,
        default='fr',
        verbose_name=_("Langue")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Template de notification")
        verbose_name_plural = _("Templates de notification")
        ordering = ['name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.original_subject = self.subject if self.pk else ''
        self.original_body = self.body if self.pk else ''

    def __str__(self):
        return f"{self.name} ({self.get_notification_type_display()})"

    def save(self, *args, **kwargs):
        """Surcharger la méthode save pour suivre les changements."""
        is_new = self._state.adding
        super().save(*args, **kwargs)
        if not is_new:
            self.original_subject = self.subject
            self.original_body = self.body


class Notification(models.Model):
    """Modèle représentant une notification envoyée."""
    PRIORITY_LEVELS = [
        ('low', _('Faible')),
        ('medium', _('Moyenne')),
        ('high', _('Élevée')),
        ('urgent', _('Urgente')),
    ]

    STATUS_CHOICES = [
        ('pending', _('En attente')),
        ('sent', _('Envoyée')),
        ('delivered', _('Livrée')),
        ('failed', _('Échouée')),
        ('cancelled', _('Annulée')),
    ]

    # Références
    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name=_("Destinataire")
    )
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name=_("Template utilisé")
    )
    # Pour les notifications liées à des objets spécifiques
    related_reservation = models.ForeignKey(
        'reservations.Reservation',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name=_("Réservation liée")
    )
    related_concession = models.ForeignKey(
        'concessions.Concession',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name=_("Concession liée")
    )
    related_invoice = models.ForeignKey(
        'billing.Invoice',
        on
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name=_("Facture liée")
    )
    # Expéditeur (souvent le système ou un administrateur)
    sender = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_notifications',
        verbose_name=_("Expéditeur")
    )

    # Contenu de la notification
    subject = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("Objet")
    )
    body = models.TextField(verbose_name=_("Contenu"))
    notification_type = models.CharField(
        max_length=20,
        choices=NotificationTemplate.NOTIFICATION_TYPE,
        default='email',
        verbose_name=_("Type de notification")
    )
    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_LEVELS,
        default='medium',
        verbose_name=_("Priorité")
    )

    # Statut et dates
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_("Statut")
    )
    scheduled_for = models.DateTimeField(
        null=True,
        blanlank=True,
        verbose_name=_("Programmée pour")
    )
    sent_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Envoyée le")
    )
    delivered_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Livrée le")
    )
    failed_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Échouée le")
    )

    # Informations de délivrance (pour les emails/SMS)
    recipient_address = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Adresse du destinataire")
    )
    sender_address = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Adresse de l'expéditeur")
    )
    external_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("ID externe (service de notification)")
    )
    error_message = models.TextField(
        blank=True,
        verbose_name=_("Message d'erreur")
    )

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Notification")
        verbose_name_plural = _("Notifications")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['notification_type']),
            models.Index(fields=['recipient']),
            models.Index(fields=['scheduled_for']),
            models.Index(fields=['sent_at']),
        ]

    def __str__(self):
        return f"{self.notification_type} à {self.recipient} - {self.subject[:50]}"

    def save(self, *args, **kwargs):
        """Surcharger la méthode save pour gérer les dates et le statut."""
        # Si c'est une nouvelle notification et qu'elle n'est pas programmée, la définir comme immédiatement envoyable
        if self._state.adding and not self.scheduled_for:
            self.scheduled_for = timezone.now()

        # Si la notification est marquée comme envoyée et qu'elle n'a pas de date d'envoi, définir la date d'envoi
        if self.status == 'sent' and not self.sent_at:
            self.send_at = timezone.now()

        # Si la notification est marquée comme livrée et qu'elle n'a pas de date de livraison, définir la date de livraison
        if self.status == 'delivered' and not self.delivered_at:
            self.delivered_at = timezone.now()

        # Si la notification est marquée comme échouée et qu'elle n'a pas de date d'échec, définir la date d'échec
        if self.status == 'failed' and not self.failed_at:
            self.failed_at = timezone.now()

        super().save(*args, **kwargs)

    @property
    def is_pending(self):
        """Vérifier si la notification est en attente."""
        return self.status == 'pending'

    @property
    def is_sent(self):
        """Vérifier si la notification a été envoyée."""
        return self.status == 'sent'

    @property
    def is_delivered(self):
        """Vérifier si la notification a été livrée."""
        return self.status == 'delivered'

    @property
    def is_failed(self):
        """Vérifier si la notification a échoué."""
        return self.status == 'failed'

    def mark_as_sent(self):
        """Marquer la notification comme envoyée."""
        self.status = 'sent'
        self.sent_at = timezone.now()
        self.save(update_fields=['status', 'sent_at'])

    def mark_as_delivered(self):
        """Marquer la notification comme livrée."""
        self.status = 'delivered'
        self.delivered_at = timezone.now()
        self.save(update_fields=['status', 'delivered_at'])

    def mark_as_failed(self, error_message=None):
        """Marquer la notification comme échouée."""
        self.status = 'failed'
        self.failed_at = timezone.now()
        if error_message:
            self.error_message = error_message
        self.save(update_fields=['status', 'failed_at', 'error_message'])

    def cancel(self):
        """Annuler la notification."""
        if self.status in ['sent', 'delivered']:
            return False, "Impossible d'annuler une notification déjà envoyée ou livrée"
        self.status = 'cancelled'
        self.save(update_fields=['status'])
        return True, "Notification annulée avec succès"