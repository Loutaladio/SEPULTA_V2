"""Modèles pour l'application Rapports."""
from django.db import models
from django.contrib.auth import get_user_model
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.core.validators import URLValidator

from users.models import User

User = get_user_model()


class ReportTemplate(models.Model):
    """Modèle représentant un template de rapport."""
    REPORT_TYPE = [
        ('occupancy', _('Taux d\'occupation')),
        ('financial', _('Financier')),
        ('usage', _('Usage des concessions')),
        ('demographic', _('Démographique')),
        ('custom', _('Personnalisé')),
    ]

    FORMAT_CHOICES = [
        ('pdf', _('PDF')),
        ('excel', _('Excel')),
        ('csv', _('CSV')),
        ('html', _('HTML')),
    ]

    name = models.CharField(max_length=100, unique=True, verbose_name=_("Nom du template"))
    description = models.TextField(blank=True, verbose_name=_("Description"))
    report_type = models.CharField(
        max_length=20,
        choices=REPORT_TYPE,
        default='custom',
        verbose_name=_("Type de rapport")
    )
    format = models.CharField(
        max_length=10,
        choices=FORMAT_CHOICES,
        default='pdf',
        verbose_name=_("Format de sortie")
    )
    # Configuration du rapport (JSON ou paramètres spécifiques)
    configuration = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Configuration")
    )
    # Requête SQL personnalisée ou définition de rapport
    query_definition = models.TextField(
        blank=True,
        verbose_name=_("Définition de la requête")
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Actif"))
    is_scheduled = models.BooleanField(default=False, verbose_name=_("Programmé"))
    schedule_cron = models.CharField(
        max_length=100,
        blank=True,
        verbose_name=_("Cron de planification")
    )
    last_generated = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_("Dernière génération")
    )
    next_scheduled = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name=_("Prochaine programmation")
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_report_templates',
        verbose_name=_("Créé par")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Template de rapport")
        verbose_name_plural = _("Templates de rapports")
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.get_report_type_display()})"


class GeneratedReport(models.Model):
    """Modèle représentant un rapport généré."""
    STATUS_CHOICES = [
        ('pending', _('En attente')),
        ('processing', _('En cours de traitement')),
        ('completed', _('Terminé')),
        ('failed', _('Échoué')),
    ]

    # Références
    template = models.ForeignKey(
        ReportTemplate,
        on_delete=models.CASCADE,
        related_name='generated_reports',
        verbose_name=_("Template utilisé")
    )
    generated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generated_reports',
        verbose_name=_("Généré par")
    )

    # Informations du rapport
    title = models.CharField(
        max_length=200,
        verbose_name=_("Titre du rapport")
    )
    description = models.TextField(
        blank=True,
        verbose_name=_("Description")
    )
    report_type = models.CharField(
        max_length=20,
        verbose_name=_("Type de rapport")
    )
    format = models.CharField(
        max_length=10,
        verbose_name=_("Format")
    )
    # Paramètres utilisés pour la génération
    parameters = models.JSONField(
        default=dict,
        blank=True,
        verbose_name=_("Paramètres utilisés")
    )
    # Période couverte par le rapport
    period_start = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Période de début")
    )
    period_end = models.DateField(
        null=True,
        blank=True,
        verbose_name=_("Période de fin")
    )

    # Statut et dates
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name=_("Statut")
    )
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Début du traitement")
    )
    completed_at = models.DateTimeField(
        null=,
        blank=True,
        verbose_name=_("Fin du traitement")
    )

    # Fichier résultant
    file_path = models.CharField(
        max_length=500,
        blank=True,
        verbose_name=_("Chemin du fichier")
    )
    file_size = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Taille du fichier (bytes)")
    )
    # Pour les rapports en ligne, on pourrait stocker le contenu directement
    content = models.TextField(
        blank=True,
        verbose_name=_("Contenu du rapport (pour les formats texte)")
    )

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Rapport généré")
        verbose_name_plural = _("Rapports générés")
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['template']),
            models.Index(fields=['generated_by']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"

    def save(self, *args, **kwargs):
        """Surcharger la méthode save pour gérer les dates et le statut."""
        # Définir la date de début du traitement si le statut passe à 'processing'
        if self.status == 'processing' and not self.started_at:
            self.started_at = timezone.now()

        # Définir la date de fin du traitement si le statut passe à 'completed' ou 'failed'
        if self.status in ['completed', 'failed'] and not self.completed_at:
            self.completed_at = timezone.now()

        super().save(*args, **kwargs)

    @property
    def is_ready(self):
        """Vérifier si le rapport est prêt à être téléchargé/consulté."""
        return self.status == 'completed'

    @property
    def processing_time(self):
        """Calculer le temps de traitement en secondes."""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

    def mark_as_processing(self):
        """Marquer le rapport comme en cours de traitement."""
        self.status = 'processing'
        self.started_at = timezone.now()
        self.save(update_fields=['status', 'started_at'])

    def mark_as_completed(self, file_path=None, file_size=None, content=None):
        """Marquer le rapport comme terminé."""
        self.status = 'completed'
        self.completed_at = timezone.now()
        if file_path is not None:
            self.file_path = file_path
        if file_size is not None:
            self.file_size = file_size
        if content is not None:
            self.content = content
        self.save(update_fields=['status', 'completed_at', 'file_path', 'file_size', 'content'])

    def mark_as_failed(self, error_message=None):
        """Marquer le rapport comme ayant échoué."""
        self.status = 'failed'
        self.completed_at = timezone.now()
        # On pourrait stocker l'erreur quelque part, mais pour simplifier on laisse tel quel
        self.save(update_fields=['status', 'completed_at'])

    def get_download_url(self):
        """Obtenir l'URL de téléchargement du rapport."""
        if self.file_path:
            from django.urls import reverse
            # En supposant qu'il y ait une vue pour télécharger les rapports
            return reverse('reports:download', kwargs={'report_id': self.id})
        return None