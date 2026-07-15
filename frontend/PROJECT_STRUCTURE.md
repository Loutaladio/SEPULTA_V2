# SEPULTA V2 Frontend - Flet Application Structure
"""
Flet-based cross-platform application for cemetery management
Supports Web, Desktop (Windows/Mac/Linux), and Mobile (iOS/Android)
"""

FRONTEND_STRUCTURE = """
sepfunta_frontend/
├── main.py                 # Application entry point
├── assets/                 # Static assets (logos, icons, images)
│   ├── icons/
│   ├── images/
│   └── logos/
├── components/             # Reusable UI components
│   ├── layout/            # Layout components (header, footer, sidebar)
│   ├── navigation/        # Navigation components (menu, tabs)
│   ├── forms/             # Form components (inputs, buttons, dialogs)
│   ├── cards/             # Card components (stats, plots, reservations)
│   ├── maps/              # Map components (leaflet integration)
│   └── charts/            # Chart components (reporting)
├── screens/               # Application screens/pages
│   ├── auth/              # Authentication screens
│   │   ├── login.py
│   │   ├── mfa_verification.py
│   │   └── register.py
│   ├── dashboard/         # Dashboard screens
│   │   └── overview.py
│   ├── maps/              # Map/GIS screens
│   │   ├── cemetery_map.py
│   │   └── plot_details.py
│   ├── reservations/      # Reservation workflow screens
│   │   ├── plot_selection.py
│   │   ├── deceased_info.py
│   │   └── confirmation.py
│   ├── concessions/       # Concessions management
│   │   ├── list.py
│   │   ├── detail.py
│   │   └── renewal.py
│   ├── billing/           # Billing and payments
│   │   ├── invoices.py
│   │   ├── payments.py
│   │   └── history.py
│   ├── reports/           # Reporting and exports
│   │   ├── dashboard.py
│   │   └── exports.py
│   └── admin/             # Administration screens
│       ├── users.py
│       ├── settings.py
│       └── cemetery_config.py
├── services/              # Business logic and API communication
│   ├── api_client.py      # REST API client
│   ├── auth_service.py    # Authentication handling
│   ├── map_service.py     # GIS/map operations
│   └── notification_service.py  # Notification handling
├── utils/                 # Utility functions and helpers
│   ├── constants.py       # Application constants
│   ├── validators.py      # Input validation
│   ├── formatters.py      # Data formatting
│   └── helpers.py         # General helper functions
├── styles/                # Theme and styling
│   ├── theme.py           # Flet Theme configuration
│   ├── colors.py          # Color palette definitions
│   └── typography.py      # Typography settings
├── models/                # Data models (mirroring backend where needed)
│   ├── user.py
│   ├── plot.py
│   ├── reservation.py
│   └── concession.py
├── routes.py              # Application routing/navigation
├── config.py              # Application configuration
└── requirements.txt       # Python dependencies
"""

# Flet Theme Configuration based on CDC specifications
"""
FLET_THEME_CONFIG = {
    "color_scheme": {
        "primary": "#00C49A",      # Accent de marque
        "primary_variant": "#00A882",  # Accent hover
        "secondary": "#64748B",    # Texte secondaire
        "background": "#F8FAFC",   # Fond principal (clair)
        "surface": "#FFFFFF",      # Surface/cartes
        "error": "#EF4444",        # État danger
        "warning": "#F97316",      # État attention
        "info": "#3B82F6",         # État info
        "success": "#00C49A",      # État succès
    },
    "color_scheme_dark": {
        "primary": "#00C49A",
        "primary_variant": "#00A882",
        "secondary": "#94A3B8",
        "background": "#0A0F1E",   # Fond sombre (écrans d'auth)
        "surface": "#1E293B",
        "error": "#EF4444",
        "warning": "#F97316",
        "info": "#3B82F6",
        "success": "#00C49A",
    },
    "typography": {
        "display_large": {"font_size": 36, "font_weight": "bold"},
        "display_medium": {"font_size": 28, "font_weight": "bold"},
        "display_small": {"font_size": 24, "font_weight": "bold"},
        "headline_large": {"font_size": 24, "font_weight": "bold"},
        "headline_medium": {"font_size": 20, "font_weight": "bold"},
        "headline_small": {"font_size": 18, "font_weight": "semi-bold"},
        "title_large": {"font_size": 18, "font_weight": "semi-bold"},
        "title_medium": {"font_size": 16, "font_weight": "semi-bold"},
        "title_small": {"font_size": 15, "font_weight": "medium"},
        "body_large": {"font_size": 16, "font_weight": "regular"},
        "body_medium": {"font_size": 14, "font_weight": "regular"},
        "body_small": {"font_size": 12, "font_weight": "regular"},
        "label_large": {"font_size": 14, "font_weight": "medium"},
        "label_medium": {"font_size": 12, "font_weight": "medium"},
        "label_small": {"font_size": 11, "font_weight": "medium"},
    },
    "spacing": {
        "xs": 4,   # extra small
        "sm": 8,   # small
        "md": 12,  # medium
        "lg": 16,  # large
        "xl": 20,  # extra large
        "xxl": 24, # double extra large
        "xxxl": 32, # triple extra large
        "xxxxl": 48, # quadruple extra large
    },
    "shape": {
        "corner_radius": 12,  # Coins arrondis 12px pour les cartes
    }
}

# Responsive Breakpoints for Flet (as per CDC)
"""
RESPONSIVE_BREAKPOINTS = {
    "mobile": {"max_width": 599},      # < 600px
    "tablet": {"min_width": 600, "max_width": 1023},  # 600-1024px
    "desktop": {"min_width": 1024},    # > 1024px
}

# Responsive layout behaviors
"""
RESPONSIVE_BEHAVIOR = {
    "mobile": {
        "navigation": "bottom_navigation_bar",  # NavigationBar en bas
        "layout": "stacked_columns",            # Colonnes empilées
        "tables": "vertical_cards",             # Tableaux → cartes verticales
    },
    "tablet": {
        "navigation": "compact_sidebar_icon_only_sidebar",      # Sidebar réduite en icônes
        "layout": "responsive_grid",            # Grille adaptative
        "tables": "optional_horizontal_scroll", # Scroll horizontal optionnel
    },
    "desktop": {
        "navigation": "full_sidebar",           # Sidebar complète
        "layout": "multi_column",               # Mise en page multi-colonnes
        "tables": "full_horizontal_scroll",     # Scroll horizontal complet
    }
}
"""