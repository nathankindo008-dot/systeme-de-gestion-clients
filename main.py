"""
Point d'entrée principal de SIGASC
Lance l'application Tkinter avec AppGUI
"""

import sys
import traceback
import ttkbootstrap as ttk
from pathlib import Path

# Ajouter src/ au path Python
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.logger import setup_logger
from src.services.database.database_manager import DatabaseManager
from src.app.gui.app_gui import AppGUI
from src import config

logger = setup_logger(__name__)


def main():
    """Fonction principale - Lance l'app SIGASC"""
    try:
        logger.info("=" * 80)
        logger.info("🚀 DÉMARRAGE DE SIGASC")
        logger.info("=" * 80)
        logger.info(f"Configuration chargée depuis: {config.PROJECT_ROOT}")
        logger.info(f"Base de données: {config.DB_PATH}")
        logger.info(f"Logs: {config.LOG_FILE}")
        logger.info(f"Thème: {config.THEME}")
        
        # 🔥 INITIALISER LA BASE DE DONNÉES
        db = DatabaseManager()
        logger.info("✓ DatabaseManager initialisé avec succès")
        
        # Afficher les stats
        stats = db.get_stats()
        logger.info(f"Stats BD: {stats['nb_clients']} clients, {stats['nb_transactions']} transactions, {stats['nb_scores']} scores")
        
        # Créer la fenêtre principale avec ttkbootstrap
        root = ttk.Window(themename=config.THEME)
        logger.info(f"✓ Fenêtre Tkinter créée: {config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        
        # 🔥 INITIALISER L'INTERFACE PRINCIPALE
        app = AppGUI(root, db)
        
        logger.info("=" * 80)
        logger.info("Application prête. Entrée dans la boucle Tkinter.")
        logger.info("=" * 80)
        
        # Lancer la boucle d'événements
        root.mainloop()
        
        logger.info("🛑 Application fermée correctement.")
        db.close()
        
    except Exception as e:
        logger.critical(f"❌ Erreur critique au démarrage: {e}")
        logger.critical(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
