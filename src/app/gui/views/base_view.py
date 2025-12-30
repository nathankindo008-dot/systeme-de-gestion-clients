"""
Classe de base pour toutes les views
Fournit une interface commune et des méthodes utiles
"""

from abc import ABC, abstractmethod
import tkinter as tk
import ttkbootstrap as ttk
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class BaseView(ttk.Frame, ABC):
    """
    Classe de base pour les views (pages) de l'application
    
    Hérite de ttk.Frame pour s'intégrer à Tkinter.
    Chaque page (Import, Audit, Analyse, etc.) hérite de cette classe.
    """
    
    def __init__(self, parent, controller=None, db=None):
        """
        Initialise une view
        
        Args:
            parent: Widget parent (généralement la zone de contenu)
            controller: Contrôleur de l'application (optionnel)
            db: DatabaseManager (optionnel)
        """
        super().__init__(parent)
        self.parent = parent
        self.controller = controller
        self.db = db
        
        # Configure le style avec fond du thème
        from src.app.gui import theme
        self.configure(padding=0)
        
        # Créer l'interface
        self.create_widgets()
        logger.debug(f"View {self.__class__.__name__} créée")
    
    @abstractmethod
    def create_widgets(self):
        """Crée les widgets de la view. À implémenter dans les sous-classes."""
        pass
    
    def clear(self):
        """Efface tous les widgets"""
        for widget in self.winfo_children():
            widget.destroy()
    
    def refresh(self):
        """Rafraîchit les données affichées. À override si nécessaire."""
        logger.debug(f"Refreshing {self.__class__.__name__}")
    
    def show_info(self, message: str):
        """Affiche un message d'info"""
        logger.info(message)
    
    def show_error(self, message: str):
        """Affiche un message d'erreur"""
        logger.error(message)
    
    def show_success(self, message: str):
        """Affiche un message de succès"""
        logger.info(f"✓ {message}")
