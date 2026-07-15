"""Modèles pour l'application Facturation."""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal

from reservations.models import Reservation
from concessions.models import Concession
from users.models import User

User = get_user_model()


class Invoice(models.Model):
    """Modèle représentant une facture."""
    INVOICE_TYPE = [
        ('reservation', _('Facture de réservation')),
        ('concession', _('Facture de concession')),
        ('renewal', _('Facture de renouvellement')),
        ('transfer', _('Facture de transfert')),
        ('other', _('Autre')),
    ]

    STATUS_CHOICES = [
        ('draft', _('Brouillon')),
        ('issued', _('Émise')),
        ('paid', _('Payée')),
        ('partial', _('Partiellement payée')),
        ('overdue', _('En retard')),
        ('cancelled', _('Annulée')),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('cash', _('Espèces')),
        ('bank_transfer', _('Virement bancaire')),
        ('mobile_money', _('Mobile Money')),
        ('airtel_money', _('Airtel Money')),
        ('check', _('Chèque')),
        ('credit_card', _('Carte bancaire')),
        ('other', _('Autre')),
    ]

    # Références
    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices',
        verbose_name=_("Réservation associée")
    )
    concession = models.ForeignKey(
        Concession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices',
        verbose_name=_("Concession associée")
    )
    # Facture pouvant être liée à un utilisateur directement (ex: frais administratifs)
    issued_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_invoices',
        verbose_name=_("Facturée à")
    )
    issued_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='issued_invoices',
        verbose_name=_("Émise par")
    )

    # Informations de la facture
    invoice_number = models.CharField(
        max_length=50,
        unique=True,
        verbose_name=_("Numéro de facture")
    )
    invoice_type = models.CharField(
        max_length=20,
        choices=INVOICE_TYPE,
        default='other',
        verbose_name=_("Type de facture")
    )
    issue_date = models.DateField(
        default=timezone.now,
        verbose_name=_("Date d'émission")
    )
    due_date = models.DateField(
        verbose_name=_("Date d'échéance")
    )
    paid_date = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Date de paiement")
    )

    # Montants
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueProvider(Decimal('0.00'))],
        verbose_name=_("Sous-total")
    )
    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name=_("Taux de TVA (%)")
    )
    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        editable=False,
        verbose_name=_("Montant de la TVA")
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        editable=False,
        validators=[MinValueProvider(Decimal('0.00'))],
        verbose_name=_("Montant total")
    )
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueProvider(Decimal('0.00'))],
        verbose_name=_("Montant versé")
    )
    balance_due = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        editable=False,
        validators=[MinValueProvider(Decimal('0.00'))],
        verbose_name=_("Solde dû")
    )

    # Statut et paiement
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        verbose_name=_("Statut")
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        blank=True,
        verbose_name=_("Méthode de paiement")
    )
    payment_reference = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Référence de paiement")
    )

    # Informations supplémentaires
    description = models.TextField(
        blank=True,
        verbose_name=_("Description")
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Facture")
        verbose_name_plural = _("Factures")
        ordering = ['-issue_date', '-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['invoice_number']),
            models.Index(fields=['due_date']),
            models.Index(fields=['issued_to']),
        ]

    def __str__(self):
        return f"Facture {self.invoice_number} - {self.get_invoice_type_display()}"

    def save(self, *args, **kwargs):
        """Surcharger la méthode save pour calculer les taxes et les totaux."""
        # Calcul du montant de la TVA
        if self.tax_rate > 0:
            self.tax_amount = (self.subtotal * self.tax_rate) / 100
        else:
            self.tax_amount = Decimal('0.00')

        # Calcul du total
        self.total_amount = self.subtotal + self.tax_amount

        # Calcul du solde dû
        self.balance_due = max(0, self.total_amount - self.amount_paid)

        # Mettre à jour le statut basé sur le paiement
        if self.status == 'draft':
            # Ne pas changer le statut si c'est toujours un brouillon
            pass
        elif self.amount_paid >= self.total_amount:
            self.status = 'paid'
            if not self.paid_date:
                self.paid_date = timezone.now().date()
        elif self.amount_paid > 0:
            self.status = 'partial'
        elif self.due_date < timezone.now().date():
            self.status = 'overdue'
        else:
            self.status = 'issued'

        super().save(*args, **kwargs)

    def clean(self):
        """Validation personnalisée du modèle."""
        super().clean()
        # S'assurer qu'au moins une référence est fournie
        if not self.reservation and not self.concession and not self.issued_to:
            raise ValidationError(_("Une facture doit être liée à une réservation, une concession ou un utilisateur."))

        # La date d'échéance doit être postérieure à la date d'émission
        if self.due_date < self.issue_date:
            raise ValidationError(_("La date d'échéance doit être postérieure à la date d'émission."))

        # Le montant versé ne peut pas dépasser le total
        if self.amount_paid > self.total_amount:
            raise ValidationError(_("Le montant versé ne peut pas dépasser le montant total."))

    @property
    def is_overdue(self):
        """Vérifier si la facture est en retard."""
        return (
            self.status not in ['paid', 'cancelled'] and
            self.due_date < timezone.now().date()
        )

    @property
    def is_paid(self):
        """Vérifier si la facture est entièrement payée."""
        return self.status == 'paid'

    def mark_as_paid(self, amount=None, payment_method=None, reference=None):
        """Marquer la facture comme payée."""
        if amount is None:
            amount = self.balance_due
        else:
            amount = min(amount, self.balance_due)  # Ne pas payer plus que ce qui est dû

        self.amount_paid += Decimal(str(amount))
        if payment_method:
            self.payment_method = payment_method
        if reference:
            self.payment_reference = reference

        self.save()
        return self.amount_paid

    def apply_payment(self, amount, payment_method=None, reference=None):
        """Alias pour mark_as_paid pour maintenir la compatibilité."""
        return self.mark_as_paid(amount, payment_method, reference)

    def get_absolute_url(self):
        """Retourner l'URL absolue pour afficher cette facture."""
        from django.urls import reverse
        return reverse('billing:invoice-detail', kwargs={'pk': self.pk})


class Payment(models.Model):
    """Modèle représentant un paiement effectué."""
    PAYMENT_TYPE = [
        ('invoice', _('Paiement de facture')),
        ('deposit', _('Dépôt')),
        ('advance', _('Paiement anticipé')),
        ('refund', _('Remboursement')),
        ('other', _('Autre')),
    ]

    # Références
    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name='payments',
        null=True,
        blank=True,
        verbose_name=_("Facture associée")
    )
    reservation = models.ForeignKey(
        Reservation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name=_("Réservation associée")
    )
    concession = models.ForeignKey(
        Concession,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='payments',
        verbose_name=_("Concession associée")
    )
    made_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='made_payments',
        verbose_name=_("Effectué par")
    )
    received_by = models.ForeignKey(
        User,
        on
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_payments',
        verbose_name=_("Reçu par")
    )

    # Détails du paiement
    payment_date = models.DateTimeField(
        default=timezone.now,
        verbose_name=_("Date de paiement")
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name=_("Montant")
    )
    payment_type = models.CharField(
        max_length=20,
        choices=PAYMENT_TYPE,
        default='invoice',
        verbose_name=_("Type de paiement")
    )
    payment_method = models.CharField(
        max_length=20,
        choices=Invoice.PAYMENT_METHOD_CHOICES,
        verbose_name=_("Méthode de paiement")
    )
    transaction_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("ID de transaction")
    )
    # Pour les paiements électroniques/mobiles
    gateway_response = models.TextField(
        blank=True,
        verbose_name=_("Réponse de la passerelle de paiement")
    )
    is_verified = models.BooleanField(
        default=False,
        verbose_name=_("Vérifié")
    )

    # Informations supplémentaires
    description = models.TextField(
        blank=True,
        verbose_name=_("Description")
    )
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )

    class Meta:
        verbose_name = _("Paiement")
        verbose_name_plural = _("Paiements")
        ordering = ['-payment_date']
        indexes = [
            models.Index(fields=['payment_date']),
            models.Index(fields=['payment_type']),
            models.Index(fields=['payment_method']),
        ]

    def __str__(self):
        return f"Paiement {self.id} - {self.amount} {self.get_payment_method_display()}"

    def save(self, *args, **kwargs):
        """Surcharger la méthode save pour mettre à jour la facture associée si applicable."""
        super().save(*args, **kwargs)
        # Si ce paiement est associé à une facture, mettre à jour le montant payé de la facture
        if self.invoice:
            self.invoice.amount_paid = sum(p.amount for p in self.invoice.payments.all())
            self.invoice.save()