# SEPULTA V2 - Application de Gestion de Cimetière
## Projet reconstruit selon le Cahier des Charges GI2-2026

## 📋 Structure du Projet

```
SEPULTA-V2/
├── backend/                 # Django Ninja + PostGIS API
│   ├── requirements.txt     # Dependances Python backend
│   └── [Django project to be initialized]
├── frontend/                # Flet Application (Python/Flutter)
│   ├── requirements.txt     # Dependances Python frontend
│   └── [Flet app to be initialized]
├── docs/                    # Documentation
│   └── Cahier_des_Charges_GI2_2026_041130.pdf
├── assets/                  # Ressources statiques
│   └── logo/                # Logos officiels SEPULTA (voir GUIDE_INTEGRATION_LOGO.md)
├── .claude/                 # Configuration Claude Code
│   └── skills/              # Skills installés (ui-ux-pro-max, etc.)
├── README.md                # Ce fichier
├── BRIEF_MAITRE_SEPULTA_V2.md  # Brief détaillé du projet
├── PREMIER_MESSAGE_A_COLLER.md # Instructions initiales
└── setup.ps1                # Script d'initialisation (déjà exécuté)
```

## ⚙️ Spécifications Techniques (Non Négociables)

### Backend
- **Framework**: Django Ninja (Python) - API typée
- **Base de données**: PostgreSQL + **PostGIS** (OBLIGATOIRE pour coordonnées géographiques)
- **Communication**: API RESTful documentée OpenAPI/Swagger
- **Authentification**: Email/Mot de passe + **MFA email obligatoire**
- **Sécurité**: TLS partout, mots de passe hachés (Argon2), audit trail immuable

### Frontend
- **Framework**: Flet (Python/Flutter) - même codebase pour web/desktop/mobile
- **Responsive**: Breakpoints Flet natifs (pas de media queries CSS)
  - Mobile (< 600px): navigation tiroir/barre inférieure
  - Tablette (600-1024px): sidebar réduite en icônes
  - Desktop (> 1024px): sidebar complète, multi-colonnes
- **Thème**: Palette couleurs CDC §2 (#00C49A accent, #0A0F1E sombre, etc.)
- **Typographie**: Inter, hiérarchie stricte 12/13/14/16/18/24/28/36px

## 🎯 Phases de Développement (À suivre SANS paralléliser)

### Phase 0 - Setup ✅ (En cours)
- Dossier de projet propre (pas de réutilisation ancien repo)
- Structure: backend/ + frontend/ séparés
- Communication UNIQUEMENT via API REST
- CDC lu et compris

### Phase 1 - Backend (Django Ninja + PostGIS)
- Modèles: User/RBAC, Cemetery/Zone, Plot (PointField), Reservation, DeceasedPerson, Concession, Exhumation, Invoice, Payment, PlotStatusLog
- API typée complète, Swagger généré, testée via `/api/v1/docs`
- MFA email + JWT + RBAC (logique V1 reprise proprement)

### Phase 2 - Design System Flet
- Thème centralisé (`ft.Theme`) avec palette §2
- Composants réutilisables: carte statistique, badge de statut, boutons, champ formulaire, sidebar adaptative

### Phase 3 - Écrans (dans cet ordre)
1. Login + MFA (écran le plus visible)
2. Carte interactive SIG
3. Tableau de bord
4. Réservations (client + validation staff)
5. Concessions + Exhumations
6. Facturation + Paiements
7. Utilisateurs (admin)
8. Configuration terrain (admin)
9. Reporting/exports

### Phase 4 - Tests de bout en bout réels
- Pour chaque écran: utilisateur test réel → workflow complet → vérification en base
- Test responsive sur 3 tailles pour chaque écran

### Phase 5 - Déploiement
- Backend Django sur Railway (comme V1)
- Frontend Flet buildé en mode web

## ✅ Définition de "Terminé"
- Zéro donnée factice affichée nulle part
- Zéro lien/bouton non fonctionnel
- Zéro écran non responsive
- Chaque fonctionnalité CDC §2 à §7 vérifiable
- `python manage.py check` et migrations sans erreur
- App Flet démarre en mode web sans erreur console

## 📝 Prochaines Étapes Immédiates
1. Initialiser le projet Django Ninja dans backend/
2. Initialiser l'application Flet dans frontend/
3. Configurer la base de données PostgreSQL + PostGIS
4. Établir la communication API REST entre backend et frontend
5. Commencer Phase 1 (Backend) conformément au planning

---
*Projet reconstruit selon les spécifications du Cahier des Charges GI2-2026*
*Date: 2026-07-12*