"""
Configuration WSGI pour le projet SEPULTA V2.

Elle expose l'appelable WSGI en tant que variable de niveau module nommée ``application``.

Pour plus d'informations sur ce fichier, veuillez voir
https://docs.djangoproject.com/en/4.2/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sepulta_backend.settings')

application = get_wsgi_application()