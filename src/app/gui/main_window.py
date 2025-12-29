"""MainWindow - Fenêtre principale (version avec dashboard)"""

import tkinter as tk
import ttkbootstrap as ttk
from pathlib import Path
from src.app.gui.views.clients_view import ClientsView

from src.app.gui.navbar import Navbar
from src.app.gui.views.dashboard_view import DashboardView
from src.app.gui.views.import_view import ImportView
from src.app.gui.views.audit_view import AuditView
from src.app.gui.views.analysis_view import AnalysisView
from src.app.gui.views.viz_view import VizView
from src.app.gui.views.scoring_view import ScoringView
from src.app.gui.views.export_view import ExportView
from src.app.gui.views.settings_view import SettingsView
from src.services.database.database_manager import DatabaseManager
from src.utils.logger import setup_logger
from src import config

logger = setup_logger(__name__)


class MainWindow:
    """Fenêtre principale SIGASC"""
    
    def __init__(self, root: tk.Tk):
        """
        Initialise la fenêtre principale
        
        Args:
            root: Widget Tk racine
        """
        self.root = root
        self.root.title(config.WINDOW_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.root.minsize(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT)
        
        # Initialiser la DB
        self.db = DatabaseManager(config.DATABASE_PATH)
        logger.info(f"✓ Database initialisée: {config.DATABASE_PATH}")
        
        # Créer la UI
        self._create_ui()
        
        logger.info("✓ MainWindow initialisée")
    
    def _create_ui(self):
        """Crée l'interface utilisateur"""
        
        # Container principal
        container = ttk.Frame(self.root)
        container.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)
        container.pack_propagate(False)
        
        # Navbar
        self.navbar = Navbar(container, self._on_nav_click)
        self.navbar.pack(side=tk.LEFT, fill=tk.Y)
        
        # Conteneur des pages
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Dictionnaire des pages
        self.pages = {}
        
        # Créer les pages
        self._create_pages()
        
        # Afficher le dashboard par défaut
        self.show_page("dashboard")
    
    def _create_pages(self):
        """Crée toutes les pages"""
        
        pages_config = [
            ("dashboard", "Dashboard", DashboardView),
            ("clients", "👥 Clients", ClientsView),
            ("import", "Import", ImportView),
            ("audit", "Audit", AuditView),
            ("analysis", "Analyse", AnalysisView),
            ("visualization", "Visualisations", VizView),
            ("scoring", "Scoring", ScoringView),
            ("export", "Export", ExportView),
            ("settings", "Paramètres", SettingsView),
        ]
        
        for page_id, page_name, PageClass in pages_config:
            # Créer un frame pour la page
            frame = ttk.Frame(self.main_frame)
            frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
            frame.pack_forget()  # Caché par défaut
            
            # Instancier la page
            page = PageClass(frame, self.db)
            page.pack(fill=tk.BOTH, expand=True)
            
            self.pages[page_id] = {
                "frame": frame,
                "page": page,
                "name": page_name,
            }
            
            logger.info(f"✓ Page créée: {page_name} ({page_id})")
    
    def show_page(self, page_id: str):
        """
        Affiche une page
        
        Args:
            page_id: ID de la page
        """
        # Cacher toutes les pages
        for page_data in self.pages.values():
            page_data["frame"].pack_forget()
        
        # Afficher la page demandée
        if page_id in self.pages:
            self.pages[page_id]["frame"].pack(fill=tk.BOTH, expand=True)
            logger.info(f"📄 Page affichée: {self.pages[page_id]['name']}")
    
    def _on_nav_click(self, page_id: str):
        """
        Callback quand on clique sur la navbar
        
        Args:
            page_id: ID de la page
        """
        self.show_page(page_id)
    
    def close(self):
        """Ferme l'application"""
        self.db.close()
        self.root.destroy()
        logger.info("✓ Application fermée")
# Duplicate helper removed - pages are created inside the MainWindow class
