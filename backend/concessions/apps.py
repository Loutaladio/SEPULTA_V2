"""Concessions app configuration for SEPULTA V2."""
from django.apps import AppConfig


class ConcessionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'concessions'
    verbose_name = 'Gestion des concessions'