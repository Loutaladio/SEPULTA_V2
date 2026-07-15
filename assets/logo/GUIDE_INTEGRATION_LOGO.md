# Logo SEPULTA — Guide d'intégration

## Ce qui est fourni

**Sources vectoriels (SVG) — à conserver, base de tout le reste :**
- `sepulta_icon.svg` — icône seule, fond crème `#F1EEDF` (usage par défaut)
- `sepulta_icon_transparent.svg` — icône seule, sans fond (à poser sur n'importe quelle couleur)
- `sepulta_icon_white.svg` — monochrome blanc (fonds sombres, documents imprimés)
- `sepulta_icon_dark.svg` — fond sombre marque `#0A0F1E` (favicon alternatif, thème sombre)
- `sepulta_wordmark_dark.svg` / `sepulta_wordmark_light.svg` — logo horizontal complet (icône + "SEPULTA" + tagline), pour l'en-tête du login et les documents

**PNG prêts à l'emploi (générés depuis les SVG, toujours nets) :**

| Fichier | Taille | Usage |
|---|---|---|
| `favicon.ico` | 16/32/48px (multi-résolution) | Onglet navigateur |
| `favicon-16x16.png`, `favicon-32x32.png`, `favicon-48x48.png` | — | Favicon PNG alternatif |
| `apple-touch-icon.png` | 180×180 | Icône iOS quand le site est ajouté à l'écran d'accueil |
| `icon-192x192.png`, `icon-512x512.png` | — | Manifest PWA (Android/Chrome) |
| `icon-128x128.png` | 128×128 | Icône générique app/desktop |
| `icon-transparent-*.png` | 64/128/256/512 | Intégration sur fond coloré (sidebar, header) |
| `icon-white-*.png` | 128/512 | Sur fond sombre |
| `icon-dark-512.png` | 512×512 | Variante fond sombre marque |
| `wordmark-dark.png`, `wordmark-light.png` | 680×180 | Logo complet avec texte, page de login |

## Où les placer dans le projet Django (SEPULTA V1)

```
static/img/
├── favicon.ico
├── icon-192x192.png
├── icon-512x512.png
├── apple-touch-icon.png
├── icon-transparent-256.png    (déjà référencé dans reservations.html comme logo.png — voir note ci-dessous)
├── wordmark-dark.png
└── sepulta_icon.svg
```

## Modifications à faire dans le code

### 1. Remplacer l'ancien `static/img/logo.png`
Le fichier `reservations.html` référence déjà `/static/img/logo.png`. Remplace-le par `icon-transparent-256.png` (renommé `logo.png`) pour que ce changement soit automatiquement pris en compte sans toucher au HTML.

### 2. Ajouter le favicon dans le `<head>` de CHAQUE template
Actuellement absent de toutes les pages. Ajouter cette ligne juste après `<meta charset="UTF-8">` dans `login.html`, `dashboard.html`, `map.html`, `reservations.html`, `billing.html`, `users.html`, `concessions.html` :

```html
<link rel="icon" type="image/x-icon" href="/static/img/favicon.ico">
<link rel="apple-touch-icon" href="/static/img/apple-touch-icon.png">
```

### 3. Logo sur la page de login
Dans `login.html`, remplacer le bloc texte `.logo-name` / `.logo-tagline` actuel par l'image du wordmark, ou garder le texte et ajouter l'icône SVG juste au-dessus (recommandé — le SVG inline reste net à n'importe quelle taille et charge plus vite qu'un PNG) :

```html
<div class="logo">
    <svg width="48" height="48" viewBox="0 0 512 512" style="margin-bottom:12px;">
        <path d="M 197 344 L 197 234 A 59 59 0 0 1 315 234 L 315 344"
              fill="none" stroke="#00D4AA" stroke-width="24"
              stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="207" y="256" width="32" height="92" rx="3" fill="#94A3B8"/>
        <rect x="273" y="256" width="32" height="92" rx="3" fill="#94A3B8"/>
        <path d="M 241 348 L 241 214 L 256 180 L 271 214 L 271 348 Z" fill="#00D4AA"/>
    </svg>
    <div class="logo-name">SEPUL<span>TA</span></div>
    <div class="logo-tagline">Gestion Funéraire Professionnelle</div>
</div>
```
(Couleur `#00D4AA` utilisée ici pour matcher exactement l'accent déjà défini dans `login.html`, légèrement différent du `#00C49A` des autres pages — c'est intentionnel dans la V1 existante, ne pas "corriger" sans vérifier avec le reste de la charte.)

### 4. Manifest PWA (optionnel mais recommandé, CDC §3 "accessible 24h/24")
Créer `static/manifest.json` :
```json
{
  "name": "SEPULTA — Gestion Funéraire",
  "short_name": "SEPULTA",
  "icons": [
    { "src": "/static/img/icon-192x192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/static/img/icon-512x512.png", "sizes": "512x512", "type": "image/png" }
  ],
  "theme_color": "#00C49A",
  "background_color": "#0A0F1E",
  "display": "standalone"
}
```
Et référencer dans le `<head>` : `<link rel="manifest" href="/static/manifest.json">`

## Pour le projet V2 (Flet)

Les mêmes fichiers PNG/SVG sont directement réutilisables : Flet accepte les assets dans un dossier `assets/` référencé via `ft.app(assets_dir="assets")`, et les composants `ft.Image(src="icon-512x512.png")` ou `ft.Icon` pour l'intégration dans l'UI. Le SVG peut être rendu via `ft.Image` avec un chemin `.svg` (Flet supporte le SVG nativement).
