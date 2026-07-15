"""Sérialiseurs pour l'application Users dans l'API Ninja."""
from ninja import Schema
from typing import Optional

from .models import User


class UserSchema(Schema):
    """Schéma pour la représentation de l'utilisateur dans l'API."""
    id: int
    username: str
    email: str
    first_name: str
    last_name: str
    phone_number: Optional[str] = None
    role: str
    is_staff: bool
    is_active: bool
    mfa_enabled: bool
    date_joined: str

    class Config:
        orm_mode = True


class UserCreateSchema(Schema):
    """Schéma pour la création d'un utilisateur."""
    username: str
    email: str
    password: str
    first_name: str
    last_name: str
    phone_number: Optional[str] = None
    role: str = 'client'

class UserUpdateSchema(Schema):
    """Schéma pour la mise à jour d'un utilisateur."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

class TokenSchema(Schema):
    """Schéma pour les tokens d'authentification."""
    access: str
    refresh: str

class MFASessionSchema(Schema):
    """Schéma pour la vérification MFA."""
    user_id: int
    token: str