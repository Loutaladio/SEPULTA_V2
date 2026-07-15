"""Administration des modèles utilisateur pour SEPULTA V2."""
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _

from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Administration du modèle utilisateur personnalisé."""

    # Champs à afficher dans la liste
    list_display = (
        'username', 'email', 'first_name', 'last_name',
        'role', 'is_staff', 'is_active', 'mfa_enabled'
    )

    # Filtres dans la barre latérale droite
    list_filter = (
        'role', 'is_staff', 'is_superuser', 'is_active',
        'mfa_enabled', 'groups'
    )

    # Champs de recherche
    search_fields = (
        'username', 'first_name', 'last_name', 'email'
    )

    # Organisation des champs dans le formulaire d'édition
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Infos personnelles'), {
            'fields': ('first_name', 'last_name', 'email', 'phone_number')
        }),
        (_('Permissions'), {
            'fields': ('role', 'is_active', 'is_staff', 'is_superuser',
                      'groups', 'user_permissions'),
        }),
        (_('MFA'), {
            'fields': ('mfa_enabled', 'mfa_secret'),
            'classes': ('collapse',),  # Réduit par défaut
        }),
        (_('Dates importantes'), {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')
        }),
    )

    # Champs en lecture normale
    readonly_fields = ('date_joined', 'last_login', 'created_at', 'updated_at')

    # Champs pour l'ajout d'un nouvel utilisateur
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2',
                      'first_name', 'last_name', 'role'),
        }),
    )

    ordering = ('username',)
    filter_horizontal = ('groups', 'user_permissions',)