"""
Configuration centralisée pour SIGASC
Chemin, DB, logs, constantes métier, thèmes, etc.
"""

import os
from pathlib import Path
from datetime import datetime

# ============================================================================
# CHEMINS
# ============================================================================
PROJECT_ROOT = Path(__file__).parent.parent  # sigasc/
SRC_DIR = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
AUDIT_REPORTS_DIR = REPORTS_DIR / "audit"
SCORING_REPORTS_DIR = REPORTS_DIR / "scoring"
EXPORTS_DIR = REPORTS_DIR / "exports"
TESTS_DIR = PROJECT_ROOT / "tests"

# Créer les dossiers s'ils n'existent pas
for directory in [
    RAW_DATA_DIR,
    PROCESSED_DATA_DIR,
    AUDIT_REPORTS_DIR,
    SCORING_REPORTS_DIR,
    EXPORTS_DIR,
]:
    directory.mkdir(parents=True, exist_ok=True)

# ============================================================================
# DATABASE
# ============================================================================
DB_PATH = PROJECT_ROOT / "clients.db"
DB_TIMEOUT = 30  # secondes

# ============================================================================
# LOGGING
# ============================================================================
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / f"sigasc_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL

# ============================================================================
# UI TKINTER
# ============================================================================
WINDOW_TITLE = "SIGASC - Système Intégré de Gestion & Analyse des Clients"
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 800
THEME = "litera"  # ttkbootstrap theme: litera (clair et moderne), cosmo, flatly, etc.

# ============================================================================
# CONSTANTES MÉTIER
# ============================================================================
RISQUE_LEVELS = {
    "BAS": (0, 33),
    "MOYEN": (33, 67),
    "ÉLEVÉ": (67, 100),
}

REGIONS = ["Île-de-France", "Auvergne-Rhône-Alpes", "Occitanie", "Nouvelle-Aquitaine", "Bretagne", "Autre"]
SEXES = ["Masculin", "Féminin"]  # Seulement Masculin et Féminin

# Z-score pour détection outliers
Z_SCORE_THRESHOLD = 3

# IQR pour détection outliers
IQR_MULTIPLIER = 1.5

# Paramètres de nettoyage
MISSING_VALUE_THRESHOLD = 0.5  # >50% NA = colonne supprimée
DUPLICATE_TOLERANCE = 0.95  # % de similarité pour un doublon

# ============================================================================
# MODÈLES ANOMALIES (scikit-learn)
# ============================================================================
ISOLATION_FOREST_CONTAMINATION = 0.1  # % de points anormaux
ISOLATION_FOREST_RANDOM_STATE = 42

# ============================================================================
# SCORING
# ============================================================================
SCORING_WEIGHTS = {
    "age": 0.15,
    "revenu": 0.25,
    "anciennete": 0.20,
    "nb_transactions": 0.20,
    "montant_moyen_transaction": 0.20,
}

# ============================================================================
# EXPORTS
# ============================================================================
EXPORT_DATE_FORMAT = "%d/%m/%Y %H:%M:%S"
PDF_AUTHOR = "SIGASC Team"
PDF_TITLE = "SIGASC - Rapport d'Analyse"

# ============================================================================
# DÉVELOPPEMENT
# ============================================================================
DEBUG_MODE = False
DEMO_MODE = True  # Charger des données démo au démarrage
