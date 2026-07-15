# SEPULTA — Brief Maître de Reconstruction Professionnelle

À donner tel quel à Claude Code comme premier message, dans un **dossier vide neuf** (pas dans l'ancien repo — voir Phase 0). Joins aussi le PDF `Cahier_des_Charges_GI2_2026.pdf` dans ce dossier avant de lancer Claude Code : il doit le lire lui-même en entier, ce brief ne fait que le compléter et le traduire en exigences concrètes.

---

## 0. Identité du produit (à ne pas re-débattre, à exécuter)

- **Nom** : SEPULTA (conservé — déjà déposé dans les esprits du jury/client depuis la V1, sonorité latine sérieuse et professionnelle, se prononce bien en français comme en anglais). Alternatives si besoin de repli : *Necropolis*, *Requiem OS* — mais rester sur **SEPULTA** sauf contre-indication explicite du client.
- **Tagline** : "Gérez chaque espace. Honorez chaque mémoire." (déjà validée visuellement en V1, la garder).
- **Ton de marque** : sobre, digne, rassurant, jamais froid ni clinique. Palette sombre/teal (pas de rouge alarmiste, pas de violet flashy — un cimetière n'est pas une app de gaming).
- **Logo — concept à produire** : monogramme "S" stylisé en forme d'arche/portique funéraire minimaliste, OU pictogramme abstrait à deux colonnes verticales encadrant une forme centrale (évoquant un caveau/portail sans être macabre — inspiration : logos de cabinets d'architecture ou de gestion patrimoniale haut de gamme, pas d'iconographie religieuse explicite pour rester neutre/multiconfessionnel). Couleur unique accent teal `#00C49A` sur fond sombre `#0A0F1E`, déclinable en monochrome blanc pour usages sur fond clair. Si Claude Code a accès à un outil de génération de design (Claude Design, ou équivalent), lui demander explicitement 3 variantes de ce concept avant de choisir.

## 1. Non-négociables techniques (CDC §5, à respecter à la lettre)

| Composant | Exigence exacte du CDC |
|---|---|
| Architecture | App web responsive, API RESTful documentée OpenAPI/Swagger |
| Backend | **Django Ninja** (Python) — API typée |
| Frontend | **Flet (Python/Flutter)** — UI multiplateforme (web + desktop + mobile depuis UNE seule base de code) |
| Base de données | **PostgreSQL + PostGIS** — coordonnées géographiques réelles des caveaux |

**Implication concrète pour Claude Code** : Flet compile une seule codebase Python vers web, desktop (Windows/Mac/Linux) et mobile (iOS/Android). Ce n'est **pas** du HTML/CSS/JS — c'est un arbre de composants Python (`ft.Container`, `ft.Row`, `ft.Column`, etc.) qui gère lui-même le rendu adaptatif. **Le responsive ne se fait pas avec des media queries CSS mais avec `page.window.width` / `ResponsiveRow` / breakpoints Flet natifs** — Claude Code doit connaître ce paradigme avant d'écrire une seule ligne, sinon il va réflexer HTML/CSS et produire du code Flet mal idiomatique.

PostGIS est non négociable pour les coordonnées de caveaux (pas de simples `DecimalField` latitude/longitude comme dans la V1) — utiliser `django.contrib.gis.db.models.PointField`.

## 2. Système de design — niveau international, pas "projet étudiant"

Objectif explicite : que ce produit soit indiscernable visuellement d'un SaaS B2B professionnel (référence de qualité : Linear, Stripe Dashboard, Notion — pas de gradients criards, pas d'emojis dans l'UI, pas d'icônes fantaisistes).

**Palette de référence (à raffiner mais garder l'esprit) :**
```
Fond principal        #F8FAFC (clair) / #0A0F1E (sombre, écrans d'auth)
Surface/cartes         #FFFFFF
Bordures               #E2E8F0
Accent de marque       #00C49A
Accent hover           #00A882
Texte principal        #0F172A
Texte secondaire       #64748B
États : succès #00C49A · attention #F97316 · danger #EF4444 · info #3B82F6
```

**Typographie** : Inter (déjà validée), hiérarchie stricte de tailles (12/13/14/16/18/24/28/36px), jamais de taille arbitraire hors de cette échelle.

**Grille et espacement** : système d'espacement en base 4px/8px (4, 8, 12, 16, 20, 24, 32, 48px) — jamais de valeurs arbitraires comme `13px` ou `27px` de padding.

**Composants attendus, cohérents partout** : cartes avec ombre légère et coin arrondi 12px, boutons avec 3 variantes (primaire/secondaire/danger) et états hover/disabled explicites, badges de statut colorés cohérents avec le code couleur du CDC §2.3 (vert/orange/rouge/gris), tableaux avec en-têtes sticky et lignes zébrées légères, formulaires avec labels au-dessus des champs et messages d'erreur inline sous le champ concerné.

**Skills / ressources à utiliser par Claude Code :**
- Rechercher et lire la documentation officielle Flet sur le theming (`ft.Theme`, `ft.ColorScheme`) pour appliquer cette palette de façon centralisée, pas champ par champ.
- Si disponible dans son environnement, utiliser un skill/outil de design frontend pour valider la cohérence visuelle avant de coder chaque écran.
- Étudier la doc `ResponsiveRow` et `page.on_resize` de Flet pour le comportement adaptatif (voir §4).

## 3. Cartographie SIG (CDC §2.3) — exigence spécifique

Flet ne propose pas de composant carte interactif natif complet — Claude Code doit soit :
- Intégrer Leaflet/MapLibre dans un `WebView`/`flet.WebView` embarqué, ou
- Utiliser un composant carte tiers compatible Flet (rechercher les packages disponibles à jour, ne pas halluciner un package qui n'existe pas — vérifier sur PyPI avant de l'ajouter aux dépendances).

Le code couleur des points (vert/orange/rouge/gris, CDC §2.3) et la mise à jour en temps réel (déjà validée en V1 avec polling 15s, réutilisable comme logique métier) doivent être conservés.

## 4. Responsive — exigence non négociable, sur les 3 cibles Flet

Flet permet nativement de builder une seule fois pour web, desktop et mobile — mais ça n'est pas automatique pour autant, il faut explicitement gérer les breakpoints :

- **< 600px** (mobile) : navigation en menu tiroir ou barre inférieure (`NavigationBar`), colonnes empilées, tableaux transformés en cartes verticales plutôt que scrollés horizontalement.
- **600–1024px** (tablette) : sidebar réduite en icônes seules ou repliable.
- **> 1024px** (desktop) : sidebar complète, mise en page multi-colonnes.

**Tester réellement sur les 3 tailles avant de considérer un écran terminé** — redimensionner la fenêtre Flet en mode web (`flet run --web`) à 375px, 768px, et 1440px pour chaque écran produit.

## 5. Périmètre fonctionnel — mapping direct CDC → écrans à produire

| CDC | Écran(s) Flet | Rôles concernés |
|---|---|---|
| §2.1 RBAC + MFA | Login (email/mdp → OTP email), gestion des utilisateurs | Tous / Admin |
| §2.2 Paramétrage terrain | Écran configuration cimetière/zones (superficie, calcul auto de capacité) | Admin |
| §2.3 Carte SIG | Carte interactive temps réel | Tous (public en lecture) |
| §2.4 Réservation/validation | Formulaire réservation (client), file de validation (staff) | Client / Staff |
| §2.5 Concessions/exhumations | Suivi concessions (type, échéances, alertes), **workflow exhumation complet — absent en V1, à construire cette fois** (demande, validation admin, génération PV/autorisation PDF) | Admin/Secrétariat |
| §2.6 Financier | Facturation, paiements multi-canaux (Mobile Money, Airtel Money, espèces, virement), soldes partiels | Staff |
| §6 Notifications | Emails : MFA, confirmations, factures, alertes admin (nouvelles réservations, retards paiement, seuils places critiques — **alertes admin absentes en V1, à construire**) | Système |
| §7 Reporting | Tableau de bord (taux d'occupation, saturation, revenus), **export CSV/Excel — absent en V1, à construire** | Admin |

Les éléments marqués **"à construire"** sont des vrais manques du CDC non couverts par la V1 précédente — à ne pas oublier, ce ne sont pas des extras.

## 6. Sécurité (CDC §4) — points de vigilance stricts

- TLS partout (géré par l'hébergement en prod, mais jamais de fallback HTTP en dur dans le code).
- Mots de passe hachés (Argon2, déjà la bonne pratique de la V1, à reconduire).
- **Audit trail immuable** : chaque changement de statut de caveau doit créer un enregistrement en base, jamais modifiable/supprimable après coup (pas de `UPDATE`/`DELETE` possible sur cette table, uniquement `INSERT` — à appliquer au niveau permissions DB si possible, pas juste au niveau applicatif).

## 7. Workflow réel attendu (à tester de bout en bout, pas en théorie)

```
Citoyen (rôle client)
  → consulte la carte (public, sans compte)
  → connexion (compte créé par admin/secrétariat au préalable) + MFA email
  → réserve un caveau (formulaire réel : sélection carte → infos défunt → soumission)

Secrétariat/Admin
  → valide/rejette → si validé : concession créée, facture PDF générée + envoyée,
    caveau passe Orange→Rouge sur la carte en temps réel
  → gère les exhumations (nouveau workflow à construire, §2.5)
  → reçoit des alertes automatiques (nouvelles demandes, retards paiement, places critiques)

Agent de terrain (mobile — cas d'usage réel prioritaire)
  → change un statut de caveau depuis son téléphone sur le terrain
  → connexion rapide, interface tactile, pas de saisie complexe

Admin
  → configure le terrain (superficie, zones, calcul auto de capacité)
  → suit le reporting (occupation, saturation, revenus) et exporte en CSV/Excel
  → gère comptes/rôles et paiements
```

## 8. Plan d'action — phases à suivre dans l'ordre, ne pas paralléliser

**Phase 0 — Setup**
- Nouveau dossier de projet propre (`sepulta-v2/` ou équivalent), pas de réutilisation de l'ancien repo Django-templates.
- Structure : `backend/` (Django Ninja + PostGIS) et `frontend/` (app Flet), séparés mais communiquant uniquement via l'API REST — jamais d'accès direct à la base depuis le frontend.
- Lire le CDC en entier, produire un court résumé de compréhension avant de coder quoi que ce soit (validation que rien n'est mal interprété).

**Phase 1 — Backend (Django Ninja + PostGIS)**
- Modèles : User/RBAC, Cemetery/Zone, Plot (avec `PointField` PostGIS), Reservation, DeceasedPerson, Concession (entité dédiée cette fois, pas juste des champs sur Reservation), Exhumation (nouveau), Invoice, Payment, PlotStatusLog (audit trail immuable).
- API typée complète, Swagger généré, testée via `/api/v1/docs` avant de toucher au frontend.
- MFA email + JWT + RBAC (logique déjà validée en V1, à reprendre proprement).

**Phase 2 — Design system Flet**
- Thème centralisé (`ft.Theme`) avec la palette du §2, avant tout écran.
- Composants réutilisables : carte statistique, badge de statut, bouton primaire/secondaire, champ de formulaire avec validation inline, sidebar adaptative.

**Phase 3 — Écrans, dans cet ordre**
1. Login + MFA (écran le plus visible, doit être irréprochable)
2. Carte interactive SIG
3. Tableau de bord
4. Réservations (client + validation staff)
5. Concessions + Exhumations
6. Facturation + Paiements
7. Utilisateurs (admin)
8. Configuration terrain (admin)
9. Reporting/exports

**Phase 4 — Tests de bout en bout réels**
- Pour chaque écran : créer un utilisateur test réel, aller au bout du workflow, vérifier les données en base (pas juste "l'écran s'affiche").
- Tester responsive sur les 3 tailles pour chaque écran.

**Phase 5 — Déploiement**
- Backend Django sur Railway (comme la V1, déjà maîtrisé).
- Frontend Flet buildé en mode web, servi séparément ou intégré.

## 9. Définition de "terminé" (ne rien livrer en dessous de cette barre)

- Zéro donnée factice affichée nulle part.
- Zéro lien ou bouton qui ne fait rien.
- Zéro écran non responsive.
- Chaque fonctionnalité du CDC §2 à §7 a un écran ou un mécanisme correspondant, vérifiable.
- `python manage.py check` et les migrations passent sans erreur.
- L'app Flet se lance en mode web sans erreur console.

## 10. Comment travailler

Avancer phase par phase, ne jamais dire "terminé" sans test réel de bout en bout. À la fin de chaque phase, produire un résumé honnête : ce qui est fait et vérifié, ce qui reste, ce qui a été simplifié ou reporté avec la justification.
