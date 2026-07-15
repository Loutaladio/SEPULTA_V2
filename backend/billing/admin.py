"""Administration des modèles de facturation pour SEPULTA V2."""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

from .models import Invoice, Payment


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    """Administration du modèle de facture."""
    list_display = (
        'invoice_number', 'invoice_type', 'get_related_object',
        'issue_date', 'due_date', 'status_badge',
        'total_amount', 'amount_paid', 'balance_due'
    )
    list_filter = (
        'status', 'invoice_type', 'payment_method',
        'issue_date', 'due_date'
    )
    search_fields = (
        'invoice_number', 'description',
        'reservation__deceased_person__first_name',
        'reservation__deceased_person__last_name',
        'concession__plot__plot_number',
        'issued_to__first_name', 'issued_to__last_name'
    )
    readonly_fields = (
        'created_at', 'updated_at', 'tax_amount',
        'total_amount', 'balance_due'
    )
    ordering = ('-issue_date', '-created_at')
    date_hierarchy = 'issue_date'

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Informations de base'), {
            'fields': (
                'invoice_number', 'invoice_type', 'issued_to'
            )
        }),
        (_('Références associées'), {
            'fields': ('reservation', 'concession'),
            'classes': ('collapse',)
        }),
        (_('Dates'), {
            'fields': ('issue_date', 'due_date', 'paid_date')
        }),
        (_('Montants'), {
            'fields': (
                'subtotal', 'tax_rate', 'tax_amount',
                'total_amount', 'amount_padded', 'balance_due'
            )
        }),
        (_('Paiement'), {
            'fields': ('status', 'payment_method', 'payment_reference')
        }),
        (_('Informations supplémentaires'), {
            'fields': (
                'description', 'notes'
            ),
            'classes': ('collapse',)
        }),
        (_('Métadonnées'), {
        fields: ('created_at', 'updated_at'),
        'classes': ('collapse',)
        })
    )

    def get_related_object(self, obj):
        """Retourner l'objet lié à la facture sous forme lisible."""
        if obj.reservation:
            return format_html(
                '<a href="{}" target="_blank">Réservation #{}</a>',
                reverse('admin:reservations_reservation_change', args=[obj.reservation.id]),
                obj.reservation.id
            )
        elif obj.concession:
            return format_html(
                '<a href="{}" target="_blank">Concession #{}</a>',
                reverse('admin:concessions_concession_change', args=[obj.concession.id]),
                obj.concession.id
            )
        elif obj.issued_to:
            return format_html(
                '<a href="{}" target="_blank">Utilisateur:{}</a>',
                reverse('admin:users_user_change', args=[obj.issued_to.id]),
                obj.issued_to.get_full_name() or obj.issued_to.username
            )
        return "-"
    get_related_object.short_description = _("Lié à")

    def status_badge(self, obj):
        """Afficher le statut avec une couleur."""
        colors = {
            'draft': 'gray',
            'issued': 'blue',
            'paid': 'green',
            'partial': 'orange',
            'overdue': 'red',
            'cancelled': 'darkred',
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = _("Statut")

    # Actions personnalisées
    actions = ['mark_as_paid', 'mark_as_issued', 'cancel_invoices']

    def mark_as_paid(self, request, queryset):
        """Marquer les factures sélectionnées comme payées."""
        updated = 0
        for invoice in queryset:
            if invoice.status in ['issued', 'partial']:
                invoice.amount_paid = invoice.total_amount
                invoice.paid_date = timezone.now().date()
                invoice.status = 'paid'
                invoice.save()
                updated += 1
        self.message_user(
            request,
            f"{updated} facture(s) ont été marquée(s) comme payée(s)."
        )
    mark_as_paid.short_description = _("Marquer les factures sélectionnées comme payées")

    def mark_as_issued(self, request, queryset):
        """Marquer les factures sélectionnées comme émises."""
        updated = 0
        for invoice in queryset:
            if invoice.status == 'draft':
                invoice.status = 'issued'
                invoice.save()
                updated += 1
        self.message_user(
            request,
            f"{updated} facture(s) ont été marquée(s) comme émise(s)."
        )
    mark_as_issued.short_description = _("Marquer les brouillons comme émis")

    def cancel_invoices(self, request, queryset):
        """Annuler les factures sélectionnées."""
        updated = 0
        for invoice in queryset:
            if invoice.status not in ['paid', 'cancelled']:
                invoice.status = 'cancelled'
                invoice.save()
                updated += 1
        self.message_user(
            request,
            f"{updated} facture(s) ont été annulée(s)."
        )
    cancel_invoices.short_description = _("Annuler les factures sélectionnées")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Administration du modèle de paiement."""
    list_display = (
        'id', 'short_description', 'amount',
        'payment_method', 'payment_date', 'is_verified'
    )
    list_filter = (
        'payment_type', 'payment_method', 'is_verified',
        'payment_date'
    )
    search_fields = (
        'transaction_id', 'description',
        'invoice__invoice_number',
        'reservation__deceased_person__first_name',
        'reservation__deceased_person__last_name',
        'concession__plot__plot_number',
        'made_by__first_name', 'made_by__last_name'
    )
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-payment_date',)
    date_hierarchy = 'payment_date'

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Informations de base'), {
            'fields': (
                'invoice', 'reservation', 'concession',
                'made_by', 'received_by'
            )
        }),
        (_('Détails du paiement'), {
            'fields': (
                'payment_date', 'amount', 'payment_type',
                'payment_method', 'transaction_id'
            )
        }),
        (_('Vérification'), {
            'fields': ('is_verified', 'gateway_response'),
            'classes': ('collapse',)
        }),
        (_('Informations supplémentaires'), {
            'fields': (
                'description', 'notes'
            ),
            'classes': ('collapse',)
        }),
        (_('Métadonnées'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def short_description(self, obj):
        """Retourner une description tronquée."""
        if len(obj.description) > 50:
            return obj.description[:50] + "..."
        return obj.description or "-"
    short_description.short_description = _("Description")

    # Actions personnalisées
    actions = ['mark_as_verified', 'mark_as_unverified']

    def mark_as_verified(self, request, queryset):
        """Marquer les paiements sélectionnés comme vérifiés."""
        updated = queryset.update(is_verified=True)
        self.message_user(
            request,
            f"{updated} paiement(s) ont été marqué(s) comme vérifié(s)."
        )
    mark_as_verified.short_description = _("Marquer les paiements sélectionnés comme vérifiés")

    def mark_as_unverified(self, request, queryset):
        """Marquer les paiements sélectionnés comme non vérifiés."""
        updated = queryset.update(is_verified=False)
        self.message_user(
            request,
            f"{updated} paiement(s) ont été marqué(s) comme non vérifié(s)."
        )
    mark_as_unverified.short_description = _("Marquer les paiements sélectionnés comme non vérifiés")