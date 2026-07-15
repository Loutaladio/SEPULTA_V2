"""Administration des modèles de concessions pour SEPULTA V2."""
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _

from .models import ConcessionType, Concession


@admin.register(ConcessionType)
class ConcessionTypeAdmin(admin.ModelAdmin):
    """Administration du modèle de type de concession."""
    list_display = ('name', 'duration_years', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('name',)


@admin.register(Concession)
class ConcessionAdmin(admin.ModelAdmin):
    """Administration du modèle de concession."""
    list_display = (
        'id', 'plot_short', 'owner', 'concession_type',
        'status_badge', 'payment_status_badge',
        'start_date', 'end_date', 'days_until_expiry'
    )
    list_filter = (
        'status', 'payment_status', 'concession_type',
        'start_date', 'end_date', 'created_at'
    )
    search_fields = (
        'plot__plot_number', 'plot__zone__name',
        'owner__first_name', 'owner__last_name',
        'concession_type__name'
    )
    readonly_fields = (
        'created_at', 'updated_at',
        'days_until_expiry', 'needs_renewal_label'
    )
    ordering = ('-created_at',)
    date_hierarchy = 'start_date'

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Informations de base'), {
            'fields': (
                'plot', 'concession_type', 'owner', 'co_owners'
            )
        }),
        (_('Dates'), {
            'fields': (
                'start_date', 'end_date', 'renewal_date'
            )
        }),
        (_('Statuts'), {
            'fields': ('status', 'payment_status')
        }),
        (_('Informations financières'), {
            'fields': (
                'initial_fee', 'annual_fee', 'total_paid', 'balance_due'
            )
        }),
        (_('Informations supplémentaires'), {
            'fields': (
                'special_conditions', 'notes'
            ),
            'classes': ('collapse',)
        }),
        (_('Métadonnées'), {
            'fields': (
                'created_at', 'updated_at', 'created_by'
            ),
            'classes': ('collapse',)
        }),
        (_('Informations calculées'), {
            'fields': (
                'days_until_expiry', 'needs_renewal_label'
            ),
            'classes': ('collapse',)
        }),
    )

    # Filtres horizontaux pour les relations many-to-many
    filter_horizontal = ('co_owners',)

    def plot_short(self, obj):
        """Afficher une version courte de l'identifiant de parcelle."""
        return f"{obj.plot.zone.name[:10]} {obj.plot.plot_number}"
    plot_short.short_description = _("Parcelle")

    def status_badge(self, obj):
        """Afficher le statut avec une couleur."""
        colors = {
            'active': 'green',
            'expired': 'orange',
            'terminated': 'red',
            'renewed': 'blue',
            'pending_transfer': 'purple',
        }
        color = colors.get(obj.status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = _("Statut")

    def payment_status_badge(self, obj):
        """Afficher le statut de paiement avec une couleur."""
        colors = {
            'paid': 'green',
            'partial': 'orange',
            'pending': 'red',
            'overdue': 'darkred',
        }
        color = colors.get(obj.payment_status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_payment_status_display()
        )
    payment_status_badge.short_description = _("Paiement")

    def days_until_expiry(self, obj):
        """Afficher le nombre de jours jusqu'à l'expiration."""
        days = obj.days_until_expiry
        if obj.concession_type.duration_years is None:  # Perpétuelle
            return "∞ (perpétuelle)"
        return f"{days} jours"
    days_until_expiry.short_description = _("Jours jusqu'à expiration")

    def needs_renewal_label(self, obj):
        """Afficher si la concession nécessite un renouvellement."""
        if obj.concession_type.duration_years is None:  # Perpétuelle
            return "N/A (perpétuelle)"
        needs = obj.needs_renewal
        color = "orange" if needs else "green"
        text = "Oui - Bientôt à renouveler" if needs else "Non"
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            text
        )
    needs_renewal_label.short_description = _("Besoin de renouvellement")

    # Actions personnalisées
    actions = ['mark_as_expired', 'renew_selected', 'send_renewal_notices']

    def mark_as_expired(self, request, queryset):
        """Marquer les concessions sélectionnées comme expirées."""
        updated = 0
        for concession in queryset:
            if concession.is_expired and concession.status != 'expired':
                concession.status = 'expired'
                concession.save()
                updated += 1
        self.message_user(
            request,
            f"{updated} concession(s) ont été marquée(s) comme expirée(s)."
        )
    mark_as_expired.short_description = _("Marquer les concessions expirées comme telles")

    def renew_selected(self, request, queryset):
        """Renouveler les concessions sélectionnées."""
        # Cette action nécessiterait plus d'interaction (montant à payer, etc.)
        # Pour l'instant, juste un message d'information
        self.message_user(
            request,
            "Pour renouveler des concessions, utilisez la fonction de renouvellement individuelle "
            "ou traitez-les via une interface dédiée."
        )
    renew_selected.short_description = _("Renouveler les concessions sélectionnées (info uniquement)")

    def send_renewal_notices(self, request, queryrier):
        """Envoyer des avis de renouvellement pour les concessions nécessitant un renouvellement."""
        # Cette action intégrerait le système de notification
        concessions_needing_renewal = queryset.filter(
            concession_type__duration_years__isnull=False  # Exclure les perpétuelles
        ).extra(
            where=["DATE(end_date) - DATE('now') <= 365"]  # Moins d'un an avant expiration
        )
        count = concessions_needing_renewal.count()
        self.message_user(
            request,
            f"{count} concession(s) nécessitent un avis de renouvellement. "
            "Cette fonctionnalité sera intégrée avec le système de notifications."
        )
    send_renewal_notices.short_description = _("Envoyer des avis de renouvellement")