"""
Paramètres Django pour le projet SEPULTA V2.
Généré par 'django-admin startproject' utilisant Django 4.2.

Pour plus d'informations sur ce fichier, voir
https://docs.djangoproject.com/en/4.2/topics/settings/

Pour la liste complète des paramètres et leurs valeurs, voir
https://docs.djangoproject.com/en/4.2/ref/settings/
"""

from pathlib import Path
from datetime import timedelta
import os

# Construire les chemins à l'intérieur du projet comme ceci: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Clé secrète rapide pour le développement uniquement !
# Dans la production, ceci devrait être défini via une variable d'environnement
SECRET_KEY = 'django-insecure-sepulata-dev-key-change-in-production-1234567890'


# SECURITY WARNING: ne pas exécuter avec le débogage activé en production !
DEBUG = True

ALLOWED_HOSTS = []


# Configuration de l'application

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.gis',  # Support PostGIS
    # Applications tierces
    'ninja',
    'ninja_extra',
    'corsheaders',
    'rest_framework',
    'rest_framework.authtoken',
    # Applications locales
    'users',
    'plots',
    'reservations',
    'concessions',
    'billing',
    'notifications',
    'reports',
]


MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


ROOT_URLCONF = 'sepulta_backend.urls'


TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]


WSGI_APPLICATION = 'sepulta_backend.wsgi.application'


# Base de données
# https://docs.djangoproject.com/en/4.2/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.contrib.gis.db.backends.postgis',
        'NAME': os.environ.get('DB_NAME', 'sepulta_db'),
        'USER': os.environ.get('DB_USER', 'sepulta_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', ''),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}


# Validation des mots de passe
# https://docs.djangoproject.com/en/4.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalisation
# https://docs.djangoproject.com/en/4.2/topics/i18n/

LANGUAGE_CODE = 'fr-fr'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# Fichiers statiques (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/4.2/howto/static-files/

STATIC_URL = 'static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Fichiers médias
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')


# Type de champ par défaut pour les modèles
# https://docs.djangoproject.com/en/4.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# Configuration du framework Ninja
NINJA_EXTRA = {
    'PAGINATE_PER_PAGE': 20,
    # Les classes de permission seront définies par l'application
    'PERMISSION_CLASSES': [],
}

# Configuration CORS
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
CORS_ALLOW_CREDENTIALS = True

# Configuration JWT (en utilisant simplejwt via ninja_extra ou personnalisée)
# Pour un projet Ninja pur, nous pourrions implémenter notre propre auth
# Mais pour simplifier, nous pouvons utiliser la configuration simplejwt si nécessaire
# Cette configuration sera ajustée lors de l'implémentation de l'authentification

# Configuration du journalisation
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'root': {
        'handlers': ['console'],
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': os.getenv('DJANGO_LOG_LEVEL', 'INFO'),
            'propagate': False,
        },
    },
}