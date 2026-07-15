# ETAPES SUIVANTES POUR L'INITIALISATION DES ENVIRONNEMENTS
# (À exécuter manuellement ou via scripts lorsque l'environnement bash/python sera disponible)

## BACKEND - Django Ninja + PostGIS

### 1. Création de l'environnement virtuel
```bash
cd backend
python -m venv venv
```

### 2. Activation de l'environnement
```bash
# Windows
.\venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Installation des dépendances
```bash
pip install -r requirements.txt
```

### 4. Création du projet Django
```bash
django-admin startproject sepulta_backend .
```

### 5. Configuration de la base de données PostgreSQL + PostGIS
- Créer une base de données PostgreSQL avec l'extension PostGIS
- Configurer les paramètres dans `sepulta_backend/settings.py`
- Exécuter les migrations initiales
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Création des applications Django
```bash
python manage.py startapp users
python manage.py startapp plots
python manage.py startapp reservations
python manage.py startapp concessions
python manage.py startapp billing
python manage.py startapp notifications
python manage.py startapp reports
```

### 7. Configuration de l'API Ninja
- Créer le fichier `api.py` dans chaque application
- Configurer les routes dans `sepulta_backend/urls.py`

### 8. Test de l'API
```bash
python manage.py runserver
# Accéder à http://localhost:8000/api/v1/docs pour voir la documentation Swagger
```

## FRONTEND - Flet Application

### 1. Création de l'environnement virtuel
```bash
cd ../frontend
python -m venv venv
```

### 2. Activation de l'environnement
```bash
# Windows
.\venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Installation des dépendances
```bash
pip install -r requirements.txt
```

### 4. Création de l'application Flet de base
```bash
# Créer la structure de base
mkdir -p assets components styles utils
touch main.py
```

### 5. Configuration du thème Flet
- Créer un fichier `theme.py` avec la palette CDC §2
- Configurer `ft.Theme` et `ft.ColorScheme`
- Implémenter le responsive design avec `ResponsiveRow` et `page.on_resize`

### 6. Développement des écrans (dans l'ordre spécifié)
1. `login_view.py` - Écran de connexion avec MFA
2. `map_view.py` - Carte SIG interactive avec Leaflet/MapLibre
3. `dashboard_view.py` - Tableau de bord avec métriques
4. `reservations_view.py` - Formulaire de réservation + validation staff
5. `concessions_view.py` - Gestion des concessions et exhumations
6. `billing_view.py` - Facturation et paiements multi-canaux
7. `users_view.py` - Administration des utilisateurs et rôles
8. `settings_view.py` - Configuration du terrain
9. `reports_view.py` - Reporting et export CSV/Excel

### 7. Intégration avec l'API backend
- Configurer le client HTTP pour communiquer avec le backend
- Implémenter la gestion d'état et le caching
- Gérer l'authentification JWT et le rafraîchissement de token

### 8. Test de l'application
```bash
flet run main.py --web  # Pour tester en mode web
flet run main.py        # Pour tester en mode desktop
```

## CONFIGURATION DE LA BASE DE DONNÉES POSTGIS

### Installation de PostGIS (à faire séparément selon l'OS)
#### Ubuntu/Debian:
```bash
sudo apt-get install postgresql postgresql-contrib postgis
```

#### Windows:
- Utiliser le stack builder de PostgreSQL pour installer l'extension PostGIS
- Ou utiliser les paquetages depuis https://postgis.net/windows/

### Création de la base de données
```sql
CREATE DATABASE sepulta_db;
\c sepulta_db
CREATE EXTENSION postgis;
CREATE EXTENSION postgis_topology;
```

### Configuration dans settings.py
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.contrib.gis.db.backends.postgis',
        'NAME': 'sepulta_db',
        'USER': 'your_username',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## NOTE IMPORTANTE
En raison de limitations temporaires de l'environnement d'exécution, certaines commandes ne peuvent pas être exécutées automatiquement ici.
Ces étapes doivent être suivies manuellement lorsqu'un environnement de développement complet sera disponible.

Le travail préparatoire effectué jusqu'à présent inclut:
- Lecture complète du Cahier des Charges GI2-2026
- Création de la structure de dossiers requise
- Création des fichiers requirements.txt pour backend et frontend
- Documentation de l'architecture et des spécifications
- Création des guides de structure de projet

La prochaine étape consiste à initialiser réellement les projets Django et Flet lorsque l'environnement le permettra.