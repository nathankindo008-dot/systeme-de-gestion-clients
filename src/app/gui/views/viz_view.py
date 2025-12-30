"""VizView - Page de visualisations (version moderne)"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar
)
from src.app.gui import theme
from src.services.analytics.analyzer import Analyzer
from src.services.analytics.visualizer import Visualizer
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class VizView(BaseView):
    """Page de visualisations avancées avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets de la page de visualisation avec design moderne et SCROLL"""
        
        # Frame scrollable pour toute la page
        from src.app.gui.widgets.scrollable_frame import ScrollableFrame
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        scroll_content = scroll_frame.get_content_frame()
        
        # Section principale avec padding réduit pour maximiser l'espace
        main_section = ModernSection(
            scroll_content,
            title="Visualisations",
            icon="📈",
            description="Graphiques et visualisations de vos données clients"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)  # Padding réduit
        
        content = main_section.get_content_frame()
        
        # Carte de sélection de graphiques ULTRA-RÉDUITE - très compacte pour maximiser l'espace du graphique
        graph_card = ModernCard(content, title="Types de graphiques", padding=2)
        graph_card.pack(fill=tk.X, pady=(0, 2))  # Marge verticale minimale absolue
        graph_content = graph_card.get_content_frame()
        
        graphs = [
            ("📊 Âge", "histogram_age", "primary"),
            ("💰 Revenu", "histogram_revenu", "success"),
            ("📦 Boxplot", "boxplot", "info"),
            ("🗺️ Régions", "bar_region", "warning"),
            ("🥧 Sexe", "pie_sexe", "secondary"),
            ("🎯 Âge/Revenu", "scatter", "danger"),
        ]
        
        # Grille ultra-compacte - 6 boutons en 2 lignes de 3
        graph_grid = tk.Frame(graph_content, bg=theme.SURFACE)
        graph_grid.pack(fill=tk.X, pady=2)  # Padding ultra-réduit
        
        for i, (label, graph_type, style) in enumerate(graphs):
            btn = ttk.Button(
                graph_grid,
                text=label,
                command=lambda gt=graph_type: self.show_graph(gt),
                width=14,  # Largeur encore réduite
                bootstyle=style
            )
            # Mettre en 2 lignes de 3 colonnes pour être ultra-compact
            btn.grid(row=i//3, column=i%3, padx=2, pady=2, sticky="ew")  # Padding ultra-réduit
        
        # Configurer la grille
        for i in range(3):
            graph_grid.columnconfigure(i, weight=1)
        
        # Carte de graphique moderne - MAXIMISÉE au maximum pour voir entièrement le graphique
        # Pas de titre pour maximiser l'espace du graphique
        canvas_card = ModernCard(content, title="", padding=0)  # Pas de titre, padding ZÉRO pour maximiser l'espace
        canvas_card.pack(fill=tk.BOTH, expand=True)  # Prend tout l'espace disponible
        canvas_content = canvas_card.get_content_frame()
        
        # Container pour le graphique MAXIMISÉ - padding ZÉRO pour maximiser l'espace
        self.graph_canvas_frame = tk.Frame(
            canvas_content, 
            bg=theme.SURFACE
        )
        # Utiliser fill et expand avec padding ZÉRO pour maximiser l'espace du graphique
        self.graph_canvas_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)  # Padding ZÉRO
        self.graph_canvas_frame.columnconfigure(0, weight=1)
        self.graph_canvas_frame.rowconfigure(0, weight=1)
        
        # Label de statut avec texte bien visible
        self.status_label = tk.Label(
            self.graph_canvas_frame,
            text="Sélectionnez un graphique ci-dessus...",
            font=("Segoe UI", 13),
            justify=tk.CENTER,
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN  # Texte principal pour meilleure visibilité
        )
        self.status_label.pack(expand=True, fill=tk.BOTH)
        
        # Initialiser
        self.analyzer = Analyzer(self.db) if self.db else None
        self.visualizer = Visualizer(self.analyzer) if self.analyzer else None
    
    def show_graph(self, graph_type: str):
        """Affiche un graphique"""
        try:
            if not self.visualizer:
                self.status_label.config(text="❌ Visualizer non disponible")
                return
            
            # Retirer le label de statut avant d'afficher le graphique
            self.status_label.pack_forget()
            
            self.update()
            logger.info(f"📈 Affichage graphique: {graph_type}")
            
            graph_methods = {
                "histogram_age": self.visualizer.plot_histogram_age,
                "histogram_revenu": self.visualizer.plot_histogram_revenu,
                "boxplot": self.visualizer.plot_boxplot_revenu_by_sexe,
                "bar_region": self.visualizer.plot_bar_distribution_by_region,
                "pie_sexe": self.visualizer.plot_pie_distribution_by_sexe,
                "scatter": self.visualizer.plot_scatter_age_vs_revenu,
            }
            
            method = graph_methods.get(graph_type)
            if method:
                result = method(self.graph_canvas_frame)
                if result:
                    logger.info(f"✓ Graphique {graph_type} affiché")
                else:
                    # Réafficher le label en cas d'erreur
                    self.status_label.config(text="❌ Erreur génération graphique")
                    self.status_label.pack(expand=True, fill=tk.BOTH)
            else:
                self.status_label.config(text="❌ Type de graphique inconnu")
                self.status_label.pack(expand=True, fill=tk.BOTH)
        
        except Exception as e:
            logger.error(f"❌ Erreur affichage graphique: {e}")
            self.status_label.config(text=f"❌ Erreur: {str(e)}")
            self.status_label.pack(expand=True, fill=tk.BOTH)
