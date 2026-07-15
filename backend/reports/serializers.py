"""Sérialiseurs pour l'application Rapports dans l'API Ninja."""
from ninja import Schema
from typing import Optional, List, Dict
from datetime import date, datetime
from .models import ReportTemplate, GeneratedReport
from users.models import User


class ReportTemplateSchema(Schema):
    """Schéma pour le template de rapport."""
    id: int
    name: str
    report_type: str
    format: str
    description: Optional[str] = None
    configuration: Dict = {}
    query_definition: Optional[str] = None
    is_active: bool
    is_scheduled: bool
    schedule_cron: Optional[str] = None
    last_generated: Optional[datetime] = None
    next_scheduled: Optional[datetime] = None
    created_by: int  # ID de l'utilisateur créateur
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ReportTemplateCreateSchema(Schema):
    """Schéma pour la création d'un template de rapport."""
    name: str
    report_type: str
    format: str
    description: Optional[str] = None
    configuration: Dict = {}
    query_definition: Optional[str] = None
    is_active: bool = True
    is_scheduled: bool = False
    schedule_cron: Optional[str] = None
    created_by: int


class ReportTemplateUpdateSchema(Schema):
    """Schéma pour la mise à jour d'un template de rapport."""
    name: Optional[str] = None
    report_type: Optional[str] = None
    format: Optional[str] = None
    description: Optional[str] = None
    configuration: Optional[Dict] = None
    query_definition: Optional[str] = None
    is_active: Optional[bool] = None
    is_scheduled: Optional[bool] = None
    schedule_cron: Optional[str] = None
    last_generated: Optional[datetime] = None
    next_scheduled: Optional[datetime] = None


class GeneratedReportSchema(Schema):
    """Schéma pour la représentation d'un rapport généré dans l'API."""
    id: int
    title: str
    template: int  # ID du template utilisé
    generated_by: int  # ID de l'utilisateur qui a généré le rapport
    description: Optional[str] = None
    report_type: str
    format: str
    parameters: Dict = {}
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    status: str
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    file_path: Optional[str] = None
    file_size: int = 0
    content: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class GeneratedReportCreateSchema(Schema):
    """Schéma pour la création d'un rapport généré."""
    template_id: int
    generated_by: int
    title: str
    description: Optional[str] = None
    parameters: Dict = {}
    period_start: Optional[date] = None
    period_end: Optional[date] = None


class GeneratedReportUpdateSchema(Schema):
    """Schéma pour la mise à jour d'un rapport généré."""
    title: Optional[str] = None
    description: Optional[str] = None
    parameters: Optional[Dict] = None
    foled: optio[date] = None
    period_end: Optional[date] = None
    status: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    file_path: Optional[str] = None
    file_size: Optional[int] = None
    content: Optional[str] = None


class ReportGenerationRequest(Schema):
    """Schéma pour une demande de génération de rapport."""
    template_id: int
    parameters: Dict = {}
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    async_generation: bool = False  # Si vrai, la génération est faite en arrière-plan


class ReportStatsResponse(Schema):
    """Schéma pour les statistiques des rapports."""
    total_templates: int
    active_templates: int
    scheduled_templates: int
    total_generated: int
    by_status: dict
    by_type: dict
    by_format: dict
    generated_today: int
    failed_today: int
    average_generation_time: Optional[float] = None