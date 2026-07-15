"""Administration des modèles de parcelles pour SEPULTA V2."""
from django.contrib import admin
from django.contrib.gis.admin import OSMGeoAdmin
from django.utils.translation import gettext_lazy as _

from .models import CemeteryZone, Plot


@admin.register(CemeteryZone)
class CemeteryZoneAdmin(admin.ModelAdmin):
    """Administration du modèle de zone de cimetière."""
    list_display = ('name', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('name',)


@admin.register(Plot)
class PlotAdmin(OSMGeoAdmin):
    """Administration du modèle de parcelle avec support cartographique."""
    list_display = (
        'plot_number', 'zone', 'plot_type', 'status',
        'length', 'width', 'area_size', 'created_at'
    )
    list_filter = (
        'status', 'plot_type', 'zone', 'created_at'
    )
    search_fields = ('plot_number', 'zone__name', 'notes')
    readonly_fields = ('created_at', 'updated_at', 'area_size')
    ordering = ('zone', 'plot_number')

    # Champs à afficher dans le formulaire
    fieldsets = (
        (_('Localisation'), {
            'fields': ('zone', 'plot_number', 'location')
        }),
        (_('Caractéristiques physiques'), {
            'fields': ('plot_type', 'length', 'width', 'depth')
        }),
        (_('Statut'), {
            'fields': ('status', 'notes')
        }),
        (_('Métadonnées'), {
            'fields': ('created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        }),
    )

    # Champs en lecture seule
    readonly_fields = ('created_at', 'updated_at')

    # Pour l'OSMGeoAdmin, nous voulons afficher la carte
    default_lon = 0
    default_lat = 0
    default_zoom = 2

    def area_size = None

    def area_size(self, obj):
        """Afficher la surface de la parcelle."""
        if obj.length and obj.width:
            return f"{float(obj.length) * float(obj.width):.2f} m²"
        return "-"

    area_size.short_description = _("Surface")