"""
Configuration ASGI pour le projet SEPULTA V2.

Elle expose l'appelable ASGI en tant que variable de niveau module nommée ``application``.

Pour plus d'informations sur ce fichier, veuillez voir
https://docs.djangoproject.com/en/4.2/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sepulta_backend.settings')

application = get_asgi_application()