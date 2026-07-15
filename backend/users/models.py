"""Modèles utilisateur pour l'application SEPULTA V2."""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """Modèle utilisateur personnalisé avec prise en charge des rôles et du MFA."""

    # Champs supplémentaires pour SEPULTA
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        verbose_name=_("Numéro de téléphone")
    )

    # Champs MFA
    mfa_enabled = models.BooleanField(
        default=False,
        verbose_name=_("MFA activé")
    )
    mfa_secret = models.CharField(
        max_length=32,
        blank=True,
        verbose_name=_("Secret MFA")
    )

    # Champs de rôles (peut être étendu avec des groupes Django ou un système personnalisé)
    ROLE_CHOICES = [
        ('admin', _('Administrateur')),
        ('staff', _('Personnel')),
        ('field_agent', _('Agent de terrain')),
        ('client', _('Client/Citoyen')),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='client',
        verbose_name=_("Rôle")
    )

    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Utilisateur")
        verbose_name_plural = _("Utilisateurs")
        db_table = 'users_user'

    def __str__(self):
        return self.username

    @property
    def is_admin(self):
        return self.role == 'admin' or self.is_superuser

    @property
    def is_staff_member(self):
        return self.role in ['admin', 'staff', 'field_agent']

    @property
    def is_field_agent(self):
        return self.role == 'field_agent'

    @property
    def is_client(self):
        return self.role == 'client'