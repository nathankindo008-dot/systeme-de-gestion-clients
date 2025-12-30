"""
theme.py - Palette de couleurs et styles pour l'UI SIGASC

Centralise toutes les couleurs utilisées par les widgets Tkinter afin
d'obtenir une interface cohérente et moderne, style HTML/CSS avec couleurs vives.
"""

# Couleurs de base - PALETTE BLEU/BLANC
PRIMARY = "#0066cc"       # Bleu principal (professionnel)
PRIMARY_DARK = "#0052a3"
PRIMARY_LIGHT = "#3399ff"
PRIMARY_GRADIENT = "#1a7fd9"  # Dégradé bleu
PRIMARY_VERY_LIGHT = "#e6f2ff"  # Bleu très clair pour fonds

SECONDARY = "#4a90e2"     # Bleu secondaire
SECONDARY_LIGHT = "#7bb3f0"

# Fond et surfaces - BLANC/BLEU CLAIR
BACKGROUND = "#f0f5ff"      # Fond principal (bleu très clair/blanc)
SURFACE = "#ffffff"          # Cartes et surfaces (blanc pur)
SURFACE_ALT = "#e6f2ff"      # Surfaces alternatives (bleu très clair)
SURFACE_HOVER = "#cce5ff"    # Surfaces au survol (bleu clair)
SURFACE_ELEVATED = "#ffffff" # Surfaces élevées (ombres)

# Couleurs sémantiques (vibrantes et modernes - Bootstrap 5)
SUCCESS = "#198754"          # Vert succès vif
SUCCESS_LIGHT = "#d1e7dd"   # Vert clair pour fonds
SUCCESS_DARK = "#146c43"

WARNING = "#ffc107"          # Jaune/Orange avertissement vif
WARNING_LIGHT = "#fff3cd"   # Jaune clair pour fonds
WARNING_DARK = "#ffb300"

DANGER = "#dc3545"           # Rouge danger vif
DANGER_LIGHT = "#f8d7da"     # Rouge clair pour fonds
DANGER_DARK = "#b02a37"

INFO = "#0066cc"             # Bleu info (cohérent avec PRIMARY)
INFO_LIGHT = "#e6f2ff"       # Bleu très clair pour fonds
INFO_DARK = "#0052a3"

# Couleurs supplémentaires modernes
PURPLE = "#6f42c1"           # Violet moderne
PURPLE_LIGHT = "#e2d9f3"
TEAL = "#20c997"             # Turquoise moderne
TEAL_LIGHT = "#d1f2eb"

# Textes (hiérarchie claire - BIEN VISIBLES)
TEXT_MAIN = "#1a1a1a"        # Texte principal (noir foncé pour meilleure lisibilité)
TEXT_SECONDARY = "#333333"   # Texte secondaire (gris foncé)
TEXT_MUTED = "#666666"       # Texte atténué (gris moyen)
TEXT_LIGHT = "#999999"       # Texte très clair
TEXT_ON_COLOR = "#ffffff"    # Texte sur fond coloré (blanc)
TEXT_ON_BLUE = "#ffffff"     # Texte sur fond bleu (blanc)

# Spécifique aux cartes KPI / badges (couleurs vives mais cohérentes)
KPI_CLIENTS = PRIMARY        # Bleu pour clients
KPI_SCORES = SUCCESS         # Vert pour scores
KPI_TRANSACTIONS = WARNING   # Jaune pour transactions
KPI_ANOMALIES = DANGER       # Rouge pour anomalies

# Risques
RISK_LOW = SUCCESS
RISK_MEDIUM = WARNING
RISK_HIGH = DANGER

# Ombres et bordures (pour effet de profondeur)
SHADOW_COLOR = "#00000015"   # Ombre légère (noir avec transparence)
SHADOW_COLOR_MEDIUM = "#00000025"  # Ombre moyenne
BORDER_COLOR = "#dee2e6"     # Bordure légère
BORDER_COLOR_DARK = "#adb5bd" # Bordure plus foncée
BORDER_RADIUS = 8            # Rayon des bordures arrondies (en pixels)

# Accents et highlights
ACCENT_BLUE = "#0d6efd"
ACCENT_GREEN = "#198754"
ACCENT_ORANGE = "#fd7e14"
ACCENT_PURPLE = "#6f42c1"


