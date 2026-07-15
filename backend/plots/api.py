"""Points de terminaison API pour l'application Plots."""
from typing import List, Optional
from ninja import Router
from django.shortcuts import get_object_or_404
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import Distance
from django.contrib.gis.db.models import Extent

from .models import Plot, CemeteryZone
from .serializers import (
    PlotSchema, PlotCreateSchema, PlotUpdateSchema,
    CemeteryZoneSchema
)

# Router pour les parcelles
router = Router(tags=['plots'])

# Router pour les zones de cimetière
zone_router = Router(tags=['zones'])


@zone_router.get("", response=list[CemeteryZoneSchema])
def list_zones(request):
    """Lister toutes les zones de cimetière actives."""
    zones = CemeteryZone.objects.filter(is_active=True)
    return list(zones)


@zone_router.post("", response={201: CemeteryZoneSchema, 400: dict})
def create_zone(request, name: str, description: str = ""):
    """Créer une nouvelle zone de cimetière."""
    try:
        zone = CemeteryZone.objects.create(
            name=name,
            description=description
        )
        return 201, zone
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création de la zone: {str(e)}"}


@router.get("", response=list[PlotSchema])
def list_plots(
    request,
    zone_id: Optional[int] = None,
    status: Optional[str] = None,
    plot_type: Optional[str] = None
):
    """
    Lister les parcelles avec filtres optionnels.

    Paramètres de query:
    - zone_id: Filtrer par zone de cimetière
    - status: Filtrer par statut (disponible, réservé, occupée, etc.)
    - plot_type: Filtrer par type de parcelle
    """
    queryset = Plot.objects.select_related('zone').all()

    if zone_id:
        queryset = queryset.filter(zone_id=zone_id)
    if status:
        queryset = queryset.filter(status=status)
    if plot_type:
        queryset = queryset.filter(plot_type=plot_type)

    return list(queryset)


@router.get("/{plot_id}", response={200: PlotSchema, 404: dict})
def get_plot(request, plot_id: int):
    """Récupérer une parcelle spécifique par ID."""
    try:
        plot = Plot.objects.select_related('zone').get(id=plot_id)
        return 200, plot
    except Plot.DoesNotExist:
        return 404, {"message": "Parcelle non trouvée"}


@router.post("", response={201: PlotSchema, 400: dict})
def create_plot(request, payload: PlotCreateSchema):
    """Créer une nouvelle parcelle."""
    try:
        # Vérifier que la zone existe
        zone = get_object_or_404(CemeteryZone, id=payload.zone_id)

        # Créer le point géographique
        location_point = Point(payload.longitude, payload.latitude)

        # Calculer la surface
        area_size = float(payload.length) * float(payload.width)

        # Créer la parcelle
        plot = Plot.objects.create(
            zone=zone,
            plot_number=payload.plot_number,
            plot_type=payload.plot_type,
            status='available',  # Statut par défaut
            location=location_point,
            length=payload.length,
            width=payload.width,
            depth=payload.depth,
            area_size=area_size,
            notes=payload.notes
        )
        return 201, plot
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création de la parcelle: {str(e)}"}


@router.put("/{plot_id}", response={200: PlotSchema, 400: dict, 404: dict})
def update_plot(request, plot_id: int, payload: PlotUpdateSchema):
    """Mettre à jour une parcelle existante."""
    try:
        plot = Plot.objects.get(id=plot_id)

        # Mettre à jour les champs fournis
        update_data = payload.dict(exclude_unset=True)

        # Gérer séparément la mise à jour de la localisation
        if 'latitude' in update_data and 'longitude' in update_data:
            lat = update_data.pop('latitude')
            lng = update_data.pop('longitude')
            plot.location = Point(lng, lat)

        # Récalculer la surface si longueur ou largeur change
        if 'length' in update_data or 'width' in update_data:
            length = update_data.get('length', plot.length)
            width = update_data.get('width', plot.width)
            if length and width:
                update_data['area_size'] = float(length) * float(width)

        for attr, value in update_data.items():
            setattr(plot, attr, value)

        plot.save()
        return 200, plot
    except Plot.DoesNotExist:
        return 404, {"message": "Parcelle non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour de la parcelle: {str(e)}"}


@router.delete("/{plot_id}", response={204: None, 404: dict})
def delete_plot(request, plot_id: int):
    """Supprimer une parcelle."""
    try:
        plot = Plot.objects.get(id=plot_id)
        plot.delete()
        return 204, None
    except Plot.DoesNotExist:
        return 404, {"message": "Parcelle non trouvée"}


@router.get("/{plot_id}/neighbors", response=list[PlotSchema])
def get_nearby_plots(request, plot_id: int, radius_meters: float = 50.0):
    """
    Obtenir les parcelles voisines dans un certain rayon.

    Paramètres:
    - plot_id: ID de la parcelle de référence
    - radius_meters: Rayon de recherche en mètres (défaut: 50m)
    """
    try:
        # Obtenir la parcelle de référence
        reference_plot = Plot.objects.get(id=plot_id)

        # Trouver les parcelles voisines dans le rayon spécifié
        nearby_plots = Plot.objects.filter(
            location__distance_lte=(reference_plot.location, Distance(m=radius_meters))
        ).exclude(id=plot_id)  # Exclure la parcelle elle-même

        return list(nearby_plots)
    except Plot.DoesNotExist:
        return 404, {"message": "Parcelle de référence non trouvée"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la recherche de parcelles voisines: {str(e)}"}