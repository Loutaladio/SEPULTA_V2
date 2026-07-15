"""Configuration URLS principale pour le projet SEPULTA V2."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    # API v1 - Toutes les applications
    path('api/v1/users/', include('users.api')),
    path('api/v1/plots/', include('plots.api')),
    path('api/v1/reservations/', include('reservations.api')),
    path('api/v1/concessions/', include('concessions.api')),
    path('api/v1/billing/', include('billing.api')),
    path('api/v1/notifications/', include('notifications.api')),
    path('api/v1/reports/', include('reports.api')),
]

# Servir les fichiers média en développement
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)