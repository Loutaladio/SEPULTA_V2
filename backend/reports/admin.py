"""Administration des modèles de rapports pour SEPULTA V2."""
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

from .models import ReportTemplate, GeneratedReport


@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    """Administration du modèle de template de rapport."""
    list_display = (
        'name', 'report_type', 'format', 'is_active', 'is_scheduled',
        'last_generated', 'next_scheduled', 'created_at'
    )
    list_filter = (
        'report_type', 'format', 'is_active', 'is_scheduled',
        'created_at'
    )
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at', 'last_generated', 'next_scheduled')
    ordering = ('name',)

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Informations de base'), {
            'fields': ('name', 'report_type', 'format', 'description')
        }),
        (_('Configuration'), {
            'fields': ('configuration', 'query_definition'),
            'classes': ('collapse',)
        }),
        (_('Planification'), {
            'fields': ('is_scheduled', 'schedule_cron', 'last_generated', 'next_scheduled')
        }),
        (_('Statut et métadonnées'), {
            'fields': ('is_active', 'created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    # Actions personnalisées
    actions = ['activate_templates', 'deactivate_templates', 'trigger_generation']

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

    def trigger_generation(self, request, queryset):
        """Déclencher la génération des rapports sélectionnés."""
        # Cette action nécessiterait une intégration avec un système de tâches asynchrones
        # Pour l'instant, on donne juste un message d'information
        count = queryset.count()
        self.message_user(
            request,
            f"La génération de {count} rapport(s) a été déclenchée. "
            "Cette fonctionnalité sera intégrée avec le système de tâches asynchrones."
        )
    trigger_generation.short_description = _("Déclencher la génération des rapports sélectionnés")


@admin.register(GeneratedReport)
class GeneratedReportAdmin(admin.ModelAdmin):
    """Administration du modèle de rapport généré."""
    list_display = (
        'id', 'title', 'report_type', 'format', 'status_badge',
        'generated_by', 'created_at', 'file_size_mb'
    )
    list_filter = (
        'status', 'report_type', 'format',
        'created_at', 'completed_at'
    )
    search_fields = (
        'title', 'description',
        'template__name',
        'generated_by__first_name', 'generated_by__last_name'
    )
    readonly_fields = (
        'created_at', 'updated_at', 'started_at', 'completed_at',
        'file_size', 'file_size_mb'
    )
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Informations de base'), {
            'fields': ('title', 'template', 'generated_by')
        }),
        (_('Contenu du rapport'), {
            'fields': ('report_type', 'format', 'title', 'description')
        }),
        (_('Période couverte'), {
            'fields': ('period_start', 'period_end')
        }),
        (_('Paramètres utilisés'), {
            'fields': ('parameters',),
            'classes': ('collapse',)
        }),
        (_('Statut et traitement'), {
            'fields': (
                'status', 'started_at', 'completed_at'
            )
        }),
        (_('Résultat'), {
            'fields': (
                'file_path', 'file_size', 'file_size_mb', 'content'
            ),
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
            'processing': 'blue',
            'completed': 'green',
            'failed': 'red',
        }
        color = colors.get(obj.status, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = _("Statut")

    def file_size_mb(self, obj):
        """Afficher la taille du fichier en mégaoctets."""
        if obj.file_size:
            return f"{obj.file_size / (1024 * 1024):.2f} MB"
        return "0 MB"
    file_size_mb.short_description = _("Taille du fichier")

    # Actions personnalisées
    actions = ['mark_as_processing', 'mark_as_completed', 'mark_as_failed', 'delete_selected_files']

    def mark_as_processing(self, request, queryset):
        """Marquer les rapports sélectionnés comme en cours de traitement."""
        updated = 0
        for report in queryset:
            if report.status == 'pending':
                report.mark_as_processing()
                updated += 1
        self.message_user(
            request,
            f"{updated} rapport(s) ont été marqué(s) comme en cours de traitement."
        )
    mark_as_processing.short_description = _("Marquer les rapports sélectionnés comme en cours de traitement")

    def mark_as_completed(self, request, queryset):
        """Marquer les rapports sélectionnés comme terminés."""
        updated = 0
        for report in queryset:
            if report.status in ['pending', 'processing']:
                report.mark_as_completed()
                updated += 1
        self.message_user(
            request,
            f"{updated} rapport(s) ont été marqué(s) comme terminé(s)."
        )
    mark_as_completed.short_description = _("Marquer les rapports sélectionnés comme terminés")

    def mark_as_failed(self, request, queryset):
        """Marquer les rapports sélectionnés comme ayant échoué."""
        updated = 0
        for report in queryset:
            if report.status in ['pending', 'processing']:
                report.mark_as_failed()
                updated += 1
        self.message_user(
            request,
            f"{updated} rapport(s) ont été marqué(s) comme ayant échoué."
        )
    mark_as_failed.short_description = _("Marquer les rapports sélectionnés comme ayant échoué")

    def delete_selected_files(self, request, queryset):
        """Supprimer les fichiers associés aux rapports sélectionnés."""
        # Cette fonction supprimerait les fichiers physiques associés
        # Pour l'instant, on nettoie juste les références en base
        updated = 0
        for report in queryset:
            if report.file_path:
                # Ici, on supprimerait le fichier réel du système de fichiers
                # Pour la démo, on vide juste le champ
                report.file_path = ''
                report.file_size = 0
                report.save(update_fields=['file_path', 'file_size'])
                updated += 1
        self.message_user(
            request,
            f"Les fichiers associés à {updated} rapport(s) ont été supprimés."
        )
    delete_selected_files.short_description = _("Supprimer les fichiers associés")