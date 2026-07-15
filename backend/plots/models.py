"""Modèles pour l'application Plots (gestion des parcelles/caveaux)."""
from django.contrib.gis.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class CemeteryZone(models.Model):
    """Modèle représentant une zone du cimetière."""
    name = models.CharField(
        max_length=100,
        verbose_name=_("Nom de la zone")
    )
    description = models.TextField(
        blank=True,
        verbose_name=_("Description")
    )
    # Zone géographique de la zone (polygone)
    area = models.PolygonField(
        blank=True,
        null=True,
        verbose_name=_("Zone géographique")
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name=_("Active")
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Zone du cimetière")
        verbose_name_plural = _("Zones du cimetière")
        ordering = ['name']

    def __str__(self):
        return self.name


class Plot(models.Model):
    """Modèle représentant un emplacement de sépulture (caveau)."""

    PLOT_TYPES = [
        ('single', _('Simple')),
        ('double', _('Double')),
        ('family', _('Familial')),
        ('urn', _('Urne')),
    ]

    PLOT_STATUS = [
        ('available', _('Disponible')),
        ('reserved', _('Réservé')),
        ('occupied', _('Occupé')),
        ('maintenance', _('En maintenance')),
    ]

    # Référence à la zone du cimetière
    zone = models.ForeignKey(
        CemeteryZone,
        on_delete=models.CASCADE,
        related_name='plots',
        verbose_name=_("Zone")
    )

    # Identifiant unique de la parcelle dans la zone
    plot_number = models.CharField(
        max_length=20,
        verbose_name=_("Numéro de parcelle")
    )

    # Type de parcelle
    plot_type = models.CharField(
        max_length=20,
        choices=PLOT_TYPES,
        default='single',
        verbose_name=_("Type de parcelle")
    )

    # Statut actuel de la parcelle
    status = models.CharField(
        max_length=20,
        choices=PLOT_STATUS,
        default='available',
        verbose_name=_("Statut")
    )

    # Coordonnées géographiques (obligatoire par CDC - PostGIS)
    location = models.PointField(
        verbose_name=_("Position géographique"),
        help_text=_("Coordinates GPS du parcelle")
    )

    # Dimensions physiques (en mètres)
    length = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0.1)],
        verbose_name=_("Longueur (m)")
    )

    width = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0.1)],
        verbose_name=_("Largeur (m)")
    )

    # Profondeur (pour les cercueils traditionnels)
    depth = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(0.1)],
        blank=True,
        null=True,
        verbose_name=_("Profondeur (m)")
    )

    # Informations supplémentaires
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_plots',
        verbose_name=_("Créé par")
    )

    class Meta:
        verbose_name = _("Parcelle")
        verbose_name_plural = _("Parcelles")
        unique_together = ('zone', 'plot_number')
        ordering = ['zone', 'plot_number']
        indexes = [
            models.Index(fields=['status']),
            models.Index(fields=['plot_type']),
        ]

    def __str__(self):
        return f"{self.zone.name} - {self.plot_number}"

    @property
    def area_size(self):
        """Calculer la surface de la parcelle en m²."""
        return float(self.length) * float(self.width)

    def is_available(self):
        """Vérifier si la parcelle est disponible."""
        return self.status == 'available'

    def reserve(self):
        """Réserver la parcelle."""
        if self.is_available():
            self.status = 'reserved'
            self.save(update_fields=['status'])
            return True
        return False

    def occupy(self):
        """Marquer la parcelle comme occupée."""
        if self.status in ['available', 'reserved']:
            self.status = 'occupied'
            self.save(update_fields=['status'])
            return True
        return False

    def release(self):
        """Libérer la parcelle (revenir à disponible)."""
        if self.status == 'occupied':
            self.status = 'available'
            self.save(update_fields=['status'])
            return True
        return False