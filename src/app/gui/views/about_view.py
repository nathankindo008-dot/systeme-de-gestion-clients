"""AboutView - Page À propos (version moderne)"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard
)
from src.app.gui.widgets.scrollable_frame import ScrollableFrame
from src.app.gui import theme
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class AboutView(BaseView):
    """Page À propos avec informations sur l'application et les créateurs"""
    
    def create_widgets(self):
        """Crée les widgets de la page À propos avec scroll"""
        
        # Frame scrollable
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        content = scroll_frame.get_content_frame()
        
        # Section principale
        main_section = ModernSection(
            content,
            title="À propos de SIGASC",
            icon="ℹ️",
            description="Système Intégré de Gestion & Analyse des Clients"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        section_content = main_section.get_content_frame()
        
        # Carte Description de l'application
        desc_card = ModernCard(section_content, title="Description", padding=20)
        desc_card.pack(fill=tk.X, pady=(0, 20))
        desc_content = desc_card.get_content_frame()
        
        description_text = """
SIGASC est une application complète de gestion et d'analyse de données clients. 
Elle permet de :

• Importer des données clients depuis des fichiers CSV ou Excel
• Effectuer des audits de qualité des données (détection de doublons, valeurs aberrantes)
• Analyser statistiquement les données clients
• Visualiser les données avec des graphiques interactifs
• Calculer des scores de risque pour chaque client
• Détecter des anomalies et fraudes potentielles
• Exporter les résultats en Excel ou PDF

L'application utilise des technologies modernes de machine learning pour 
l'analyse prédictive et la détection d'anomalies.
        """
        
        tk.Label(
            desc_content,
            text=description_text.strip(),
            font=("Segoe UI", 11),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN,
            wraplength=900,
            justify=tk.LEFT
        ).pack(anchor=tk.W)
        
        # Carte Informations sur les créateurs
        creators_card = ModernCard(section_content, title="Créateurs", padding=20)
        creators_card.pack(fill=tk.X, pady=(0, 20))
        creators_content = creators_card.get_content_frame()
        
        creators_text = """
Développé par l'équipe SIGASC

Cette application a été créée dans le cadre d'un projet académique 
à l'ENSEA (École Nationale Supérieure de l'Électronique et de ses Applications).

Équipe de développement :
• Nathan - Développeur principal
• Équipe SIGASC - Conception et développement

Année : 2025-2026
        """
        
        tk.Label(
            creators_content,
            text=creators_text.strip(),
            font=("Segoe UI", 11),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN,
            wraplength=900,
            justify=tk.LEFT
        ).pack(anchor=tk.W)
        
        # Carte Technologies utilisées
        tech_card = ModernCard(section_content, title="Technologies utilisées", padding=20)
        tech_card.pack(fill=tk.X, pady=(0, 20))
        tech_content = tech_card.get_content_frame()
        
        tech_text = """
• Python 3.x - Langage de programmation principal
• Tkinter / ttkbootstrap - Interface graphique moderne
• SQLite - Base de données
• Pandas - Manipulation et analyse de données
• NumPy - Calculs numériques
• Matplotlib - Visualisation de données
• Scikit-learn - Machine learning et détection d'anomalies
• ReportLab - Génération de rapports PDF
• OpenPyXL - Manipulation de fichiers Excel
        """
        
        tk.Label(
            tech_content,
            text=tech_text.strip(),
            font=("Consolas", 10),
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            wraplength=900,
            justify=tk.LEFT
        ).pack(anchor=tk.W)
        
        # Carte Version et licence
        version_card = ModernCard(section_content, title="Version et licence", padding=20)
        version_card.pack(fill=tk.X)
        version_content = version_card.get_content_frame()
        
        version_text = """
Version : 1.0.0
Date de publication : Décembre 2025

Licence : Propriétaire - Usage académique uniquement

© 2025 SIGASC Team - Tous droits réservés
        """
        
        tk.Label(
            version_content,
            text=version_text.strip(),
            font=("Segoe UI", 10),
            bg=theme.SURFACE,
            fg=theme.TEXT_SECONDARY,
            wraplength=900,
            justify=tk.LEFT
        ).pack(anchor=tk.W)

