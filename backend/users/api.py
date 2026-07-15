"""Points de terminaison API pour l'application Users."""
from typing import List
from datetime import datetime

from ninja import Router
from ninja.security import django_auth
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError

from .models import User
from .serializers import (
    UserSchema, UserCreateSchema, UserUpdateSchema,
    TokenSchema, MFASessionSchema
)

# Router pour les points de terminaison liés aux utilisateurs
router = Router(tags=['users'])

# Router pour l'authentification
auth_router = Router(tags=['auth'])


@auth_router.post("/login", response={200: TokenSchema, 400: dict})
def login(request, username: str, password: str):
    """
    Authentifier un utilisateur et retourner un token d'accès.
    Dans une implémentation réelle, ceci utiliserait JWT ou un autre mécanisme de token.
    Pour ce prototype, nous retournons un token factice.
    """
    user = authenticate(username=username, password=password)
    if user is not None:
        if user.is_active:
            # Dans une vraie application, générer un JWT ici
            # Pour ce prototype, retourner un token factice
            return 200, {
                "access": f"fake-jwt-token-for-{user.username}",
                "refresh": f"fake-refresh-token-for-{user.username}"
            }
        else:
            return 400, {"message": "Compte désactivé"}
    else:
        return 400, {"message": "Identifiants invalides"}


@auth_router.post("/mfa/verify", response={200: dict, 400: dict})
def verify_mfa(request, user_id: int, token: str):
    """
    Vérifier le token MFA pour l'utilisateur.
    Dans une implémentation réelle, ceci vérifierait le token TOTP.
    """
    try:
        user = User.objects.get(id=user_id)
        # Dans une vraie application, vérifier le token TOTP ici
        # Pour ce prototype, accepter n'importe quel token de 6 chiffres
        if len(token) == 6 and token.isdigit():
            return 200, {"message": "MFA vérifié avec succès"}
        else:
            return 400, {"message": "Token MFA invalide"}
    except User.DoesNotExist:
        return 400, {"message": "Utilisateur non trouvé"}


@router.get("", response=List[UserSchema])
def list_users(request):
    """Lister tous les utilisateurs (nécessite l'authentification)."""
    # Dans une vraie application, ajouter des vérifications de permission
    users = User.objects.all()
    return list(users)


@router.get("/{user_id}", response={200: UserSchema, 404: dict})
def get_user(request, user_id: int):
    """Récupérer un utilisateur spécifique par ID."""
    try:
        user = User.objects.get(id=user_id)
        return 200, user
    except User.DoesNotExist:
        return 404, {"message": "Utilisateur non trouvé"}


@router.post("", response={201: UserSchema, 400: dict})
def create_user(request, payload: UserCreateSchema):
    """Créer un nouvel utilisateur."""
    try:
        # Valider le mot de passe
        validate_password(payload.password)

        # Créer l'utilisateur
        user = User.objects.create_user(
            username=payload.username,
            email=payload.email,
            password=payload.password,
            first_name=payload.first_name,
            last_name=payload.last_name,
            phone_number=payload.phone_number,
            role=payload.role
        )
        return 201, user
    except DjangoValidationError as e:
        return 400, {"message": f"Erreur de validation: str(e)"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la création de l'utilisateur: {str(e)}"}


@router.put("/{user_id}", response={200: UserSchema, 400: dict, 404: dict})
def update_user(request, user_id: int, payload: UserUpdateSchema):
    """Mettre à jour un utilisateur existant."""
    try:
        user = User.objects.get(id=user_id)

        # Mettre à jour les champs fournis
        for attr, value in payload.dict(exclude_unset=True).items():
            setattr(user, attr, value)

        user.save()
        return 200, user
    except User.DoesNotExist:
        return 404, {"message": "Utilisateur non trouvé"}
    except Exception as e:
        return 400, {"message": f"Erreur lors de la mise à jour de l'utilisateur: {str(e)}"}


@router.delete("/{user_id}", response={204: None, 404: dict})
def delete_user(request, user_id: int):
    """Supprimer un utilisateur."""
    try:
        user = User.objects.get(id=user_id)
        user.delete()
        return 204, None
    except User.DoesNotExist:
        return 404, {"message": "Utilisateur non trouvé"}
```

Note: Ce fichier contient des implémentations simplifiées pour démarrer. Dans une implémentation production, vous voudriez:
1. Utiliser une authentification JWT appropriée (par exemple, avec django-ninja-extra ou simplejwt)
2. Implémenter une vraie vérification MFA TOTP
3. Ajouter des contrôles de permission appropriés
4. Gérer les cas limites et les erreurs plus proprement
5. Utiliser les variables d'environnement pour les secrets