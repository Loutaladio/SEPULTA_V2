"""Rapports app configuration for SEPULTA V2."""
from django.apps import AppConfig


class ReportsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'reports'
    verbose_name = 'Gestions des rapports et statistiques'