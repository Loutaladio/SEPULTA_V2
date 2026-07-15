"""Administration des modèles de réservations pour SEPULTA V2."""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html

from .models import Reservation, DeceasedPerson


@admin.register(DeceasedPerson)
class DeceasedPersonAdmin(admin.ModelAdmin):
    """Administration du modèle de personne décédée."""
    list_display = (
        'last_name', 'first_name', 'date_of_birth',
        'date_of_death', 'age_at_death_display', 'gender'
    )
    list_filter = ('gender', 'date_of_death', 'date_of_birth')
    search_fields = ('first_name', 'last_name', 'national_id')
    readonly_fields = ('created_at', 'updated_at', 'age_at_death_display')
    ordering = ('last_name', 'first_name')

    def age_at_death_display(self, obj):
        """Afficher l'âge au décès."""
        age = obj.age_at_death
        if age is not None:
            return f"{age} ans"
        return "Inconnu"
    age_at_dead_display.short_description = _("Âge au décès")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    """Administration du modèle de réservation."""
    list_display = (
        'id', 'deceased_person', 'plot', 'status_badge',
        'payment_status_badge', 'reservation_date', 'total_amount'
    )
    list_filter = (
        'status', 'payment_status', 'reservation_date',
        'plot__zone', 'created_at'
    )
    search_fields = (
        'deceased_person__first_name', 'deceased_person__last_name',
        'plot__plot_number', 'plot__zone__name'
    )
    readonly_fields = (
        'created_at', 'updated_at', 'balance_due',
        'reservation_date'
    )
    ordering = ('-reservation_date',)
    date_hierarchy = 'reservation_date'

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Informations de base'), {
            'fields': (
                'plot', 'deceased_person', 'requested_by',
                'reservation_date', 'start_date', 'end_date'
            )
        }),
        (_('Statuts'), {
            'fields': ('status', 'payment_status')
        }),
        (_('Informations financières'), {
            'fields': ('total_amount', 'deposit_paid', 'balance_due')
        }),
        (_('Détails de la cérémonie'), {
            'fields': ('ceremony_type', 'special_requests', 'notes'),
            'classes': ('collapse',)
        }),
        (_('Validation'), {
            'fields': ('validated_by',),
            'classes': ('collapse',)
        }),
        (_('Métadonnées'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    # Filtres horizontaux pour les relations many-to-many (le cas échéant)
    filter_horizontal = ()

    def status_badge(self, obj):
        """Afficher le statut avec une couleur."""
        colors = {
            'pending': 'orange',
            'confirmed': 'green',
            'cancelled': 'red',
            'completed': 'blue',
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
            'pending': 'red',
            'partial': 'orange',
            'paid': 'green',
            'overdue': 'darkred',
        }
        color = colors.get(obj.payment_status, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_payment_status_display()
        )
    payment_status_badge.short_description = _("Paiement")

    # Actions personnalisées
    actions = ['confirm_reservations', 'cancel_reservations']

    def confirm_reservations(self, request, queryset):
        """Confirmer les réservations sélectionnées."""
        updated = 0
        for reservation in queryset:
            if reservation.status == 'pending':
                if reservation.confirm_reservation():
                    updated += 1
        self.message_user(
            request,
            f"{updated} réservation(s) ont été confirmée(s)."
        )
    confirm_reservations.short_description = _("Confirmer les réservations sélectionnées")

    def cancel_reservations(self, request, queryset):
        """Annuler les réservations sélectionnées."""
        updated = 0
        for reservation in queryset:
            if reservation.status in ['pending', 'confirmed']:
                if reservation.cancel_reservation()):
                    updated += 1
        self.message_user(
            request,
            f"{updated} réservation(s) ont été annulée(s)."
        )
    cancel_reservations.short_description = _("Annuler les réservations sélectionnées")