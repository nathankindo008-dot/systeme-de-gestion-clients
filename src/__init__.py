"""
SIGASC - Système Intégré de Gestion & Analyse des Clients
Application de data analysis + scoring clients avec interface Tkinter + SQLite
"""

__version__ = "1.0.0"
__author__ = "Groupe SIGASC - ENSEA AS3"

from src.utils.logger import setup_logger

logger = setup_logger(__name__)
logger.info(f"SIGASC v{__version__} initialisé")
