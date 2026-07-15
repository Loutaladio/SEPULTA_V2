"""Sérialiseurs pour l'application Plots dans l'API Ninja."""
from ninja import Schema
from typing import Optional
from datetime import datetime

from .models import Plot, CemeteryZone


class CemeteryZoneSchema(Schema):
    """Schéma pour la zone de cimetière."""
    id: int
    name: str
    description: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class PlotSchema(Schema):
    """Schéma pour la représentation d'une parcelle dans l'API."""
    id: int
    zone: CemeteryZoneSchema
    plot_number: str
    plot_type: str
    status: str
    location_lat: float
    location_lng: float
    length: float
    width: float
    depth: Optional[float] = None
    area_size: float
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None

    class Config:
        orm_mode = True


class PlotCreateSchema(Schema):
    """Schéma pour la création d'une parcelle."""
    zone_id: int
    plot_number: str
    plot_type: str = 'single'
    length: float
    width: float
    depth: Optional[float] = None
    latitude: float  # Pour la localisation
    longitude: float  # Pour la localisation
    notes: Optional[str] = None


class PlotUpdateSchema(Schema):
    """Schéma pour la mise à jour d'une parcelle."""
    plot_number: Optional[str] = None
    plot_type: Optional[str] = None
    status: Optional[str] = None
    length: Optional[float] = None
    width: Optional[float] = None
    depth: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    notes: Optional[str] = None