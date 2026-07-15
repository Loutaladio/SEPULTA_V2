"""Configuration de l'application Plots pour SEPULTA V2."""
from django.apps import AppConfig


class PlotsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'plots'
    verbose_name = 'Gestion des Parcelles'