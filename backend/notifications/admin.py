"""Administration des modèles de notifications pour SEPULTA V2."""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

from .models import NotificationTemplate, Notification


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    """Administration du modèle de template de notification."""
    list_display = (
        'name', 'notification_type', 'language', 'is_active',
        'created_at', 'updated_at'
    )
    list_filter = (
        'notification_type', 'language', 'is_active',
        'created_at'
    )
    search_fields = ('name', 'subject', 'body')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('name',)

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Informations de base'), {
            'fields': ('name', 'notification_type', 'language', 'is_active')
        }),
        (_('Contenu'), {
            'fields': ('subject', 'body')
        }),
        (_('Métadonnées'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    # Actions personnalisées
    actions = ['activate_templates', 'deactivate_templates']

    def activate_templates(self, request, queryset):
        """Activer les templates sélectionnés."""
        updated = queryset.update(is_active=True)
        self.message_user(
            request,
            f"{updated} template(s) ont été activé(s)."
        )
    activate_templates.short_description = _("Activer les templates sélectionnés")

    def deactivate_templates(self, request, queryset):
        """Désactiver les templates sélectionnés."""
        updated = queryset.update(is_active=False)
        self.message_user(
            request,
            f"{updated} template(s) ont été désactivé(s)."
        )
    deactivate_templates.short_description = _("Désactiver les templates sélectionnés")


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Administration du modèle de notification."""
    list_display = (
        'id', 'recipient_short', 'notification_type', 'subject_short',
        'priority', 'status_badge', 'scheduled_for', 'sent_at'
    )
    list_filter = (
        'status', 'notification_type', 'priority',
        'scheduled_for', 'sent_at', 'created_at'
    )
    search_fields = (
        'recipient__first_name', 'recipient__last_name', 'recipient__email',
        'subject', 'body',
        'related_reservation__deceased_person__first_name',
        'related_reservation__deceased_person__last_name',
        'related_concession__plot__plot_number',
        'related_invoice__invoice_number'
    )
    readonly_fields = (
        'created_at', 'updated_at', 'sent_at', 'delivered_at', 'failed_at'
    )
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Destinataire et expéditeur'), {
            'fields': ('recipient', 'sender')
        }),
        (_('Références associées'), {
            'fields': (
                'related_reservation', 'related_concession', 'related_invoice'
            ),
            'classes': ('collapse',)
        }),
        (_('Template et contenu'), {
            'fields': ('template', 'subject', 'body', 'notification_type')
        }),
        (_('Planification et priorité'), {
            'fields': ('scheduled_for', 'priority')
        }),
        (_('Statut et dates'), {
            'fields': (
                'status', 'sent_at', 'delivered_at', 'failed_at'
            )
        }),
        (_('Informations de délivrance'), {
            'fields': (
                'recipient_address', 'sender_address', 'external_id', 'error_message'
            ),
            'classes': ('collapse',)
        }),
        (_('Métadonnées'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapsed',)
        }),
    )

    # Filtres horizontaux pour les relations many-to-many (le cas échéant)
    filter_horizontal = ()

    def recipient_short(self, obj):
        """Afficher une version courte du destinataire."""
        if obj.recipient:
            name = obj.recipient.get_full_name() or obj.recipient.username
            return f"{name} ({obj.recipient.email})"
        return "-"
    recipient_short.short_description = _("Destinataire")

    def subject_short(self, obj):
        """Afficher une version courte de l'objet."""
        if len(obj.subject) > 50:
            return obj.subject[:50] + "..."
        return obj.subject or "-"
    subject_short.short_description = _("Objet")

    def status_badge(self, obj):
        """Afficher le statut avec une couleur."""
        colors = {
            'pending': 'orange',
            'sent': 'blue',
            'delivered': 'green',
            'failed': 'red',
            'cancelled': 'gray',
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = _("Statut")

    # Actions personnalisées
    actions = ['mark_as_sent', 'mark_as_delivered', 'mark_as_failed', 'cancel_notifications']

    def mark_as_sent(self, request, queryset):
        """Marquer les notifications sélectionnées comme envoyées."""
        updated = 0
        for notification in queryset:
            if notification.status == 'pending':
                notification.mark_as_sent()
                +#+ 1
        self.message_user(
            request,
            f"{updated} notification(s) ont été marquée(s) comme envoyée(s)."
        )
    mark_as_sent.short_description = _("Marquer les notifications sélectionnées comme envoyées")

    def mark_as_delivered(self, request, queryset):
        """Marquer les notifications sélectionnées comme livrées."""
        updated = 0
        for notification in queryset:
            if notification.status == 'sent':
                notification.mark_as_delivered()
                updated += 1
        self.message_user(
            request,
            f"{updated} notification(s) ont été marquée(s) comme livrée(s)."
        )
    mark_as_delivered.short_description = _("Marquer les notifications sélectionnées comme livrées")

    def mark_as_failed(self, request, queryset):
        """Marquer les notifications sélectionnées comme échouées."""
        updated = 0
        for notification in queryset:
            if notification.status in ['pending', 'sent']:
                notification.mark_as_failed()
                updated += 1
        self.message_user(
            request,
            f"{updated} notification(s) ont été marquée(s) comme échouée(s)."
        )
    mark_as_failed.short_description = _("Marquer les notifications sélectionnées comme échouées")

    def cancel_notifications(self, request, queryset):
        """Annuler les notifications sélectionnées."""
        updated = 0
        for notification in queryset:
            if notification.status in ['pending', 'sent']:
                success, _ = notification.cancel()
                if success:
                    updated += 1
        self.message_user(
            request,
            f"{updated} notification(s) ont été annulée(s)."
        )
    cancel_notifications.short_description = _("Annuler les notifications sélectionnées")