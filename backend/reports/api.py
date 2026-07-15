"""Points de terminaison API pour l'application Rapports."""
from typing import List, Optional, Dict
from ninja import Router
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.db.models import Count, Avg, Sum
from datetime import timedelta

from .models import ReportTemplate, GeneratedReport
from .serializers import (
    ReportTemplateSchema,
    ReportTemplateCreateSchema,
    ReportTemplateUpdateSchema,
    GeneratedReportSchema,
    GeneratedReportCreateSchema,
    GeneratedReportUpdateSchema,
    ReportGenerationRequest,
    ReportStatsResponse
)
from users.models import User

# Router pour les templates de rapports
template_router = Router(tags=['templates-de-rapport'])

# Router pour les rapports générés
report_router = Router(tags=['rapports-generés'])


# Endpoints pour les templates de rapports
@template_router.get("", response=list[ReportTemplateSchema])
def list_report_templates(request):
    """Lister tous les templates de rapport actifs."""
    return list(ReportTemplate.objects.filter(is_active=True))


@template_router.get("/{template_id}", response={200: ReportTemplateSchema, 404: dict})
def get_report_template(request, template_id: int):
    """Récupérer un template de rapport spécifique par ID."""
    try:
        template = ReportTemplate.objects.get(id=template_id)
        return 200, template
    except ReportTemplate.DoesNotExist:
        return 404, {"message": "Template de rapport non trouvé"}


@template_router.post("", response={201: ReportTemplateSchema, 400: dict})
def create_report_template(request, payload: ReportTemplateCreateSchema):
    """Créer un nouveau template de rapport."""
    try:
        template = ReportTemplate.objects.create(**payload.dict())
        return 201, template
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création du template: {str(e)}"}


@template_router.put("/{template_id}", response={200: ReportTemplateSchema, 400: dict, 404: dict})
def update_report_template(request, template_id: int, payload: ReportTemplateUpdateSchema):
    """Mettre à jour un template de rapport existant."""
    try:
        template = ReportTemplate.objects.get(id=template_id)
        for attr, value in payload.dict(exclude_unset=True).items():
            setattr(template, attr, value)
        template.save()
        return 200, template
    except ReportTemplate.DoesNotExist:
        return 404, {"message": "Template de rapport non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@template_router.delete("/{template_id}", response={204: None, 404: dict})
def delete_report_template(request, template_id: int):
    """Supprimer un template de rapport."""
    try:
        template = ReportTemplate.objects.get(id=template_id)
        template.delete()
        return 204, None
    except ReportTemplate.DoesNotExist:
        return 404, {"message": "Template de rapport non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la suppression: {str(e)}"}


@template_router.post("/{template_id}/toggle-active", response={200: dict, 400: dict, 404: dict})
def toggle_template_active(request, template_id: int):
    """Activer/désactiver un template de rapport."""
    try:
        template = ReportTemplate.objects.get(id=template_id)
        template.is_active = not template.is_active
        template.save(update_fields=['is_active'])
        return 200, {
            "message": f"Template {'activé' if template.is_active else 'désactivé'} avec succès",
            "is_active": template.is_active
        }
    except ReportTemplate.DoesNotExist:
        return 404, {"message": "Template de rapport non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors du basculement: {str(e)}"}


@template_router.post("/{template_id}/toggle-scheduled", response={200: dict, 400: dict, 404: dict})
def toggle_template_scheduled(request, template_id: int):
    """Activer/désactiver la planification d'un template de rapport."""
    try:
        template = ReportTemplate.objects.get(id=template_id)
        template.is_scheduled = not template.is_scheduled
        template.save(update_fields=['is_scheduled'])
        return 200, {
            "message": f"Planification {'activée' if template.is_scheduled else 'désactivée'} avec succès",
            "is_scheduled": template.is_scheduled
        }
    except ReportTemplate.DoesNotExist:
        return 404, {"message": "Template de rapport non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors du basculement: {str(e)}"}


@template_router.post("/generate", response={200: dict, 202: dict, 400: dict})
def generate_report(request, payload: ReportGenerationRequest):
    """Générer un rapport à partir d'un template."""
    try:
        template = get_object_or_404(ReportTemplate, id=payload.template_id)
        user = get_object_or_404(User, id=1)  # Dans une vraie application, utiliser l'utilisateur authentifié

        # Créer l'enregistrement du rapport généré
        report = GeneratedReport.objects.create(
            template=template,
            generated_by=user,
            title=f"{template.name} - {timezone.now().strftime('%Y-%m-%d %H:%M')}",
            description=template.description,
            report_type=template.report_type,
            format=template.format,
            parameters=payload.dict(),
            period_start=payload.period_start,
            period_end=payload.period_end
        )

        # Si la génération asynchrone est demandée, on mettrait en file d'attente
        # Pour ce prototype, on simule une génération immédiate
        if payload.async_generation:
            # Dans une vraie application, on utiliserait Celery ou similaire
            # Pour le moment, on retourne juste un statut d'acceptation
            return 202, {
                "message": "Génération de rapport démarrée en arrière-plan",
                "report_id": report.id,
                "status": "processing"
            }
        else:
            # Génération immédiate (simulée)
            report.status = 'processing'
            report.started_at = timezone.now()
            report.save()

            # Ici, on appellerait la logique réelle de génération du rapport
            # Pour ce prototype, on simule juste la completion
            report.status = 'completed'
            report.completed_at = timezone.now()
            # En réalité, on générerait le contenu ici
            report.content = f"Rapport généré à partir du template {template.name}\n" \
                           f"Période: {report.period_start} à {report.period_end}\n" \
                           f"Paramètres: {report.parameters}"
            report.file_size = len(report.content.encode('utf-8'))
            report.save()

            return 200, {
                "message": "Rapport généré avec succès",
                "report_id": report.id,
                "download_url": f"/api/v1/reports/download/{report.id}/"
            }
    except Exception as e:
        return 400, {"message": f"Erreur lors de la génération du rapport: {str(e)}"}


@report_router.get("", response=list[GeneratedReportSchema])
def list_generated_reports(
    request,
    template_id: Optional[int] = None,
    status: Optional[str] = None,
    generated_by: Optional[int] = None,
    report_type: Optional[str] = None,
    format: Optional[str] = None
):
    """
    Lister les rapports générés avec filtres optionnels.

    Paramètres de query:
    - template_id: Filtrer par template utilisé
    - status: Filtrer par statut (en attente, traité, terminé, échoué)
    - generated_by: Filtrer par utilisateur générateur
    - report_type: Filtrer par type de rapport
    - format: Filtrer par format
    """
    queryset = GeneratedReport.objects.select_related(
        'template', 'generated_by'
    ).all()

    if template_id:
        queryset = queryset.filter(template_id=template_id)
    if status:
        queryset = queryset.filter(status=status)
    if generated_by:
        queryset = queryset.filter(generated_by_id=generated_by)
    if report_type:
        queryset = queryset.filter(report_type=report_type)
    if format:
        queryset = queryset.filter(format=format)

    return list(queryset)


@report_router.get("/{report_id}", response={200: GeneratedReportSchema, 404: dict})
def get_generated_report(request, report_id: int):
    """Récupérer un rapport généré spécifique par ID."""
    try:
        report = GeneratedReport.objects.select_related(
            'template', 'generated_by'
        ).get(id=report_id)
        return 200, report
    except GeneratedReport.DoesNotExist:
        return 404, {"message": "Rapport généré non trouvé"}


@report_router.put("/{report_id}", response={200: GeneratedReportSchema, 400: dict, 404: dict})
def update_generated_report(request, report_id: int, payload: GeneratedReportUpdateSchema):
    """Mettre à jour un rapport généré existant."""
    try:
        report = GeneratedReport.objects.get(id=report_id)

        # Mettre à jour les champs fournis
        for attr, value in payload.dict(exclude_unset=True).items():
            setattr(report, attr, value)

        report.save()
        return 200, report
    except GeneratedReport.DoesNotExist:
        return 404, {"message": "Rapport généré non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour: {str(e)}"}


@report_router.delete("/{report_id}", response={204: None, 404: dict})
def delete_generated_report(request, report_id: int):
    """Supprimer un rapport généré."""
    try:
        report = GeneratedReport.objects.get(id=report_id)
        # Ici, on supprimerait aussi le fichier associé si nécessaire
        report.delete()
        return 204, None
    except GeneratedReport.DoesNotExist:
        return 404, {"message": "Rapport généré non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la suppression: {str(e)}"}


@report_router.post("/{report_id}/regenerate", response={200: dict, 202: dict, 400: dict})
def regenerate_report(request, report_id: int, payload: ReportGenerationRequest):
    """Régénérer un rapport existant avec potentiellement de nouveaux paramètres."""
    try:
        report = get_object_or_404(GeneratedReport, id=report_id)
        template = report.template
        user = report.generated_by

        # Mettre à jour les paramètres si fournis
        if payload.parameters:
            report.parameters = payload.parameters
        if payload.period_start:
            report.period_start = payload.period_start
        if payload.period_end:
            report.period_end = payload.period_end
        # Le titre pourrait être mis à jour pour refléter la nouvelle génération
        report.title = f"{template.name} - {timezone.now().strftime('%Y-%m-%d %H:%M')} (Régénéré)"

        # Réinitialiser le statut pour une nouvelle génération
        report.status = 'pending'
        report.started_at = None
        report.completed_at = None
        report.file_path = None
        report.file_size = 0
        report.content = None
        report.save()

        # Lancer la génération (de manière similaire à l'endpoint de génération)
        if payload.async_generation:
            return 202, {
                "message": "Régénération de rapport démarrée en arrière-plan",
                "report_id": report.id,
                "status": "processing"
            }
        else:
            # Régénération immédiate
            report.status = 'processing'
            report.started_at = timezone.now()
            report.save()

            # Simuler la génération
            report.status = 'completed'
            report.completed_at = timezone.now()
            report.content = f"Rapport régénéré à partir du template {template.name}\n" \
                           f"Période: {report.period_start} à {report.period_end}\n" \
                           f"Paramètres: {report.parameters}"
            report.file_size = len(report.content.encode('utf-8'))
            report.save()

            return 200, {
                "message": "Rapport régénéré avec succès",
                "report_id": report.id,
                "download_url": f"/api/v1/reports/download/{report.id}/"
            }
    except Exception as e:
        return 400, {"message": f"Erreur lors de la régénération du rapport: {str(e)}"}


@report_router.get("/{report_id}/download")
def download_report(request, report_id: int):
    """Télécharger un rapport généré."""
    try:
        report = get_object_or_404(GeneratedReport, id=report_id)
        if report.status != 'completed':
            return 400, {"message": "Le rapport n'est pas encore prêt pour le téléchargement"}

        # Dans une vraie application, on retournerait le fichier réel
        # Pour ce prototype, on retourne juste le contenu
        from django.http import HttpResponse
        response = HttpResponse(
            content=report.content or "Contenu du rapport non disponible",
            content_type=f"application/{report.format}"
        )
        response['Content-Disposition'] = f'attachment; filename="{report.title}.{report.format}"'
        return response
    except Exception as e:
        return 400, {"message": f"Erreur lors du téléchargement du rapport: {str(e)}"}


@report_router.get("/stats/summary", response=ReportStatsResponse)
def report_summary(request):
    """Obtenir un résumé statistique des rapports."""
    total_templates = ReportTemplate.objects.count()
    active_templates = ReportTemplate.objects.filter(is_active=True).count()
    scheduled_templates = ReportTemplate.objects.filter(is_scheduled=True).count()
    total_generated = GeneratedReport.objects.count()

    # Répartition par statut
    by_status = {}
    for status_choice in GeneratedReport.STATUS_CHOICES:
        status = status_choice[0]
        count = GeneratedReport.objects.filter(status=status).count()
        by_status[status] = count

    # Répartition par type de rapport (du template)
    by_type = {}
    for report in GeneratedReport.objects.select_related('template'):
        type_ = report.template.report_type
        by_type[type_] = by_type.get(type_, 0) + 1

    # Répartition par format
    by_format = {}
    for report in GeneratedReport.objects.all():
        fmt = report.format
        by_format[fmt] = by_format.get(fmt, 0) + 1

    # Statistiques temporelles
    today = timezone.now().date()
    generated_today = GeneratedReport.objects.filter(
        created_at__date=today
    ).count()
    failed_today = GeneratedReport.objects.filter(
        status='failed',
        created_at__date=today
    ).count()

    # Temps moyen de génération (seulement pour les rapports terminés)
    completed_reports = GeneratedReport.objects.filter(
        status='completed',
        started_at__isnull=False,
        completed_at__isnull=False
    )
    if completed_reports.exists():
        avg_time = completed_reports.aggregate(
            avg_time=Avg(
                ExpressionWrapper(
                    F('completed_at') - F('started_at'),
                    output_field=DurationField()
                )
            )
        )['avg_time']
        average_generation_time = avg_time.total_seconds() if avg_time else None
    else:
        average_generation_time = None

    return {
        "total_templates": total_templates,
        "active_templates": active_templates,
        "scheduled_templates": scheduled_templates,
        "total_generated": total_generated,
        "by_status": by_status,
        "by_type": by_type,
        "by_format": by_format,
        "generated_today": generated_today,
        "failed_today": failed_today,
        "average_generation_time": average_generation_time
    }