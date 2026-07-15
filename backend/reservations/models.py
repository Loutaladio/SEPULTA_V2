"""Modèles pour l'application Réservations."""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.validators import ValidationError
from django.utils import timezone

from plots.models import Plot
from users.models import User

User = get_user_model()


class DeceasedPerson(models.Model):
    """Modèle représentant une personne décédée liée à une réservation."""
    GENDER_CHOICES = [
        ('M', _('Masculin')),
        ('F', _('Féminin')),
        ('O', _('Autre')),
    ]

    first_name = models.CharField(max_length=100, verbose_name=_("Prénom"))
    last_name = models.CharField(max_length=100, verbose_name=_("Nom de famille"))
    date_of_birth = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Date de naissance")
    )
    date_of_death = models.DateField(verbose_name=_("Date de décès"))
    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
        verbose_name=_("Sexe")
    )
    place_of_birth = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("Lieu de naissance")
    )
    place_of_death = models.CharField(
        max_length=200,
        blank=True,
        verbose_name=_("Lieu de décès")
    )
    national_id = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_("Numéro d'identification nationale")
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Personne décédée")
        verbose_name_plural = _("Personnes décédées")
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    @property
    def full_name(self):
        """Retourner le nom complet."""
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def age_at_death(self):
        """Calculer l'âge au moment du décès si la date de naissance est disponible."""
        if self.date_of_birth and self.date_of_death:
            return self.date_of_death.year - self.date_of_birth.year - (
                (self.date_of_death.month, self.date_of_death.day) <
                (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None


class Reservation(models.Model):
    """Modèle représentant une réservation de parcelle."""

    RESERVATION_STATUS = [
        ('pending', _('En attente')),
        ('confirmed', _('Confirmée')),
        ('cancelled', _('Annulée')),
        ('completed', _('Terminée')),
    ]

    PAYMENT_STATUS = [
        ('pending', _('En attente')),
        ('partial', _('Partiellement payé')),
        ('paid', _('Payé')),
        ('overdue', _('En retard')),
    ]

    # Références
    plot = models.ForeignKey(
        Plot,
        on_delete=models.PROTECT,
        related_name='reservations',
        verbose_name=_("Parcelle")
    )
    deceased_person = models.ForeignKey(
        DeceasedPerson,
        on_delete=models.PROTECT,
        related_name='reservations',
        verbose_name=_("Personne décédée")
    )
    requested_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='made_reservations',
        verbose_name=_("Demandé par")
    )
    validated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='validated_reservations',
        verbose_name=_("Validé par")
    )

    # Détails de la réservation
    reservation_date = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("Date de réservation")
    )
    start_date = models.DateField(
        verbose_name=_("Date de début")
    )
    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Date de fin")
    )

    # Statuts
    status = models.CharField(
        max_length=20,
        choices=RESERVATION_STATUS,
        default='pending',
        verbose_name=_("Statut de la réservation")
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending',
        verbose_name=_("Statut de paiement")
    )

    # Informations financières
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Montant total")
    )
    deposit_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Acompte versé")
    )
    balance_due = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        editable=False,
        verbose_name=_("Solde dû")
    )

    # Informations supplémentaires
    ceremony_type = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Type de cérémonie")
    )
    special_requests = models.TextField(
        blank=True,
        verbose_name=_("Demandes spéciales")
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Réservation")
        verbose_name_plural = _("Réservations")
        ordering = ['-reservation_date']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['payment_status']),
            models.Index(fields=['plot']),
            models.Index(fields=['requested_by']),
        ]

    def __str__(self):
        return f"Réservation {self.id} - {self.deceased_person} - {self.plot}"

    def save(self, *args, **kwargs):
        """Surcharger la méthode save pour calculer le solde dû."""
        self.balance_due = max(0, self.total_amount - self.deposit_paid)
        super().save(*args, **kwargs)

    def clean(self):
        """Validation personnalisée du modèle."""
        super().clean()
        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise ValidationError(_("La date de fin doit être postérieure à la date de début."))

    @property
    def is_active(self):
        """Vérifier si la réservation est active."""
        return self.status in ['pending', 'confirmed'] and self.payment_status != 'cancelled'

    def confirm_reservation(self, validated_by_user=None):
        """Confirmer la réservation."""
        if self.status == 'pending':
            self.status = 'confirmed'
            if validated_by_user:
                self.validated_by = validated_by_user
            # Mettre à jour le statut de la parcelle
            self.plot.reserve()
            self.save()
            return True
        return False

    def cancel_reservation(self):
        """Annuler la réservation."""
        if self.status in ['pending', 'confirmed']:
            self.status = 'cancelled'
            # Libérer la parcelle si elle était réservée
            if self.plot.status == 'reserved':
                self.plot.release()
            self.save()
            return True
        return False

    def mark_as_paid(self, amount):
        """Marquer un paiement comme effectué."""
        self.deposit_paid += amount
        self.deposit_paid = min(self.deposit_paid, self.total_amount)  # Ne pas dépasser le total
        self.save()

        # Mettre à jour le statut de paiement
        if self.deposit_paid >= self.total_amount:
            self.payment_status = 'paid'
        elif self.deposit_paid > 0:
            self.payment_status = 'partial'
        else:
            self.payment_status = 'pending'
        self.save()