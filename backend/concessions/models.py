"""Modèles pour l'application Concessions."""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timedelta

from plots.models import Plot
from users.models import User

User = get_user_model()


class ConcessionType(models.Model):
    """Type de concession (temporaire, trentenaire, perpétuelle, etc.)."""
    name = models.CharField(max_length=100, unique=True, verbose_name=_("Nom du type"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    duration_years = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name=_("Durée en années"),
        help_text=_("Laisser vide pour les concessions perpétuelles")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Actif"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Type de concession")
        verbose_name_plural = _("Types de concessions")
        ordering = ['name']

    def __str__(self):
        if self.duration_years:
            return f"{self.name} ({self.duration_years} ans)"
        return f"{self.name} (perpétuelle)"


class Concession(models.Model):
    """Modèle représentant une concession funéraire."""
    CONCESSION_STATUS = [
        ('active', _('Active')),
        ('expired', _('Expirée')),
        ('terminated', _('Résiliée')),
        ('renewed', _('Renouvelée')),
        ('pending_transfer', _('En attente de transfert')),
    ]

    PAYMENT_STATUS = [
        ('pending', _('En attente')),
        ('partial', _('Partiellement payé')),
        ('paid', _('Payé')),
        ('overdue', _('En retard')),
    ]

    # Références
    plot = models.OneToOneField(
        Plot,
        on_delete=models.PROTECT,
        related_name='concession',
        verbose_name=_("Parcelle")
    )
    concession_type = models.ForeignKey(
        ConcessionType,
        on_delete=models.PROTECT,
        related_name='concessions',
        verbose_name=_("Type de concession")
    )
    owner = models.ForeignKey(
        'users.User',  # Référence à l'utilisateur propriétaire
        on_delete=models.PROTECT,
        related_name='owned_concessions',
        verbose_name=_("Propriétaire")
    )
    # Co-titulaires éventuels (relation many-to-many)
    co_owners = models.ManyToManyField(
        'users.User',
        related_name='co_owned_concessions',
        blank=True,
        verbose_name=_("Co-titulaires")
    )

    # Détails de la concession
    start_date = models.DateField(
        default=timezone.now,
        verbose_name=_("Date de début")
    )
    end_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Date de fin")
    )
    renewal_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Date de renouvellement prévue")
    )

    # Statuts
    status = models.CharField(
        max_length=20,
        choices=CONCESSION_STATUS,
        default='active',
        verbose_name=_("Statut de la concession")
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default='pending',
        verbose_name=_("Statut de paiement")
    )

    # Informations financières
    initial_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Frais initiaux")
    )
    annual_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_("Frais annuels")
    )
    total_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Montant total versé")
    )
    balance_due = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        editable=False,
        verbose_name=_("Solde dû")
    )

    # Informations supplémentaires
    special_conditions = models.TextField(
        blank=True,
        verbose_name=_("Conditions particulières")
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_concessions',
        verbose_name=_("Créé par")
    )

    class Meta:
        verbose_name = _("Concession")
        verbose_name_plural = _("Concessions")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['payment_status']),
            models.Index(fields=['end_date']),
        ]

    def __str__(self):
        return f"Concession {self.id} - {self.plot} - {self.concession_type}"

    def save(self, *args, **kwargs):
        """Surcharger la méthode save pour calculer les dates et le solde dû."""
        # Calculer la date de fin si ce n'est pas une concession perpétuelle
        if self.concession_type.duration_years and not self.end_date:
            self.end_date = self.start_date + timedelta(days=365 * self.concession_type.duration_years)

        # Calculer la date de renouvellement (si applicable)
        if self.concession_type.duration_years and self.end_date:
            # Renewal date is typically 1 year before expiration
            self.renewal_date = self.end_date - timedelta(days=365)

        # Calculer le solde dû
        self.balance_due = max(0, (self.initial_fee + (self.annual_fee or 0)) - self.total_paid)

        super().save(*args, **kwargs)

    def clean(self):
        """Validation personnalisée du modèle."""
        super().clean()
        # Vérifier que la date de fin est postérieure à la date de début pour les concessions temporaires
        if (self.concession_type.duration_years and
            self.end_date and
            self.end_date <= self.start_date):
            raise ValidationError(_("La date de fin doit être postérieure à la date de début."))

        # Vérifier qu'une concession perpétuelle n'a pas de date de fin
        if not self.concession_type.duration_years and self.end_date:
            raise ValidationError(_("Une concession perpétuelle ne devrait pas avoir de date de fin."))

    @property
    def is_expired(self):
        """Vérifier si la concession est expirée."""
        if not self.concession_type.duration_years:  # Perpétuelle
            return False
        return self.end_date and self.end_date < timezone.now().date()

    @property
    def days_until_expiry(self):
        """Calculer le nombre de jours jusqu'à l'expiration."""
        if self.is_expired or not self.end_date:
            return 0
        delta = (self.end_date - timezone.now().date()).days
        return max(0, delta)

    @property
    def needs_renewal(self):
        """Vérifier si la concession nécessite un renouvellement bientôt."""
        if not self.concession_type.duration_years:  # Perpétuelle
            return False
        # Considérer qu'il faut renouveler quand on est à moins d'un an de l'expiration
        return self.days_until_expiry <= 365

    def renew(self, years=None, paid_amount=None):
        """Renouveler la concession."""
        if not self.can_renew():
            return False, "La concession ne peut pas être renouvelée"

        # Déterminer la durée de renouvellement
        renewal_years = years if years is not None else self.concession_type.duration_years
        if not renewal_years:  # Perpétuelle
            return False, "Les concessions perpétuelles n'ont pas besoin de renouvellement"

        # Mettre à jour les dates
        old_end_date = self.end_date
        self.end_date = self.end_date + timedelta(days=365 * renewal_years)
        self.renewal_date = self.end_date - timedelta(days=365)  # Prochaine date de renouvellement

        # Mettre à jour le statut
        self.status = 'renewed'

        # Mettre à jour le paiement si fourni
        if paid_amount is not None:
            self.total_paid += Decimal(str(paid_amount))
            self.balance_due = max(0, (self.annual_fee * renewal_years) - Decimal(str(paid_amount)))

        self.save()
        return True, "Concession renouvelée avec succès"

    def terminate(self):
        """Résilier la concession."""
        if self.status == 'terminated':
            return False, "La concession est déjà résiliée"

        self.status = 'terminated'
        self.save()
        return True, "Concession résiliée avec succès"

    def transfer_ownership(self, new_owner):
        """Transférer la propriété de la concession."""
        if not isinstance(new_owner, User):
            return False, "Le nouveau propriétaire doit être un utilisateur valide"

        old_owner = self.owner
        self.owner = new_owner
        self.status = 'pending_transfer'  # État spécial pendant le transfert
        self.save()
        return True, f"Propriété transférée de {old_owner} à {new_owner}"

    def make_payment(self, amount):
        """Effectuer un paiement sur la concession."""
        amount_decimal = Decimal(str(amount))
        if amount_decimal <= 0:
            return False, "Le montant doit être positif"

        self.total_paid += amount_decimal
        self.balance_due = max(0, self.balance_due - amount_decimal)

        # Mettre à jour le statut de paiement
        if self.balance_due == 0:
            self.payment_status = 'paid'
        elif self.total_paid > 0:
            self.payment_status = 'partial'
        else:
            self.payment_status = 'pending'

        self.save()
        return True, f"Paiement de {amount} enregistré avec succès"

    def get_remaining_years(self):
        """Obtenir le nombre d'années restantes pour une concession temporaire."""
        if not self.concession_type.duration_years or self.is_expired:
            return 0

        today = timezone.now().date()
        if today > self.end_date:
            return 0

        # Calculer approximativement les années restantes
        days_left = (self.end_date - today).days
        years_left = days_left // 365
        return max(0, int(years_left))