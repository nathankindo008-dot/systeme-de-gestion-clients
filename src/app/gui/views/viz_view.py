"""VizView - Page de visualisations (version corrigée - layout)"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.services.analytics.analyzer import Analyzer
from src.services.analytics.visualizer import Visualizer
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class VizView(BaseView):
    """Page de visualisations avancées"""
    
    def create_widgets(self):
        """Crée les widgets de la page de visualisation"""
        
        # Titre
        title = ttk.Label(
            self,
            text="📈 Visualisations",
            font=("Segoe UI", 18, "bold")
        )
        title.pack(pady=5)
        
        # Description (plus court)
        desc = ttk.Label(
            self,
            text="Sélectionnez un graphique à afficher",
            wraplength=600,
            font=("Segoe UI", 10)
        )
        desc.pack(pady=2)
        
        # Types de graphiques (3 lignes de boutons)
        graph_frame = ttk.Frame(self)
        graph_frame.pack(fill=tk.X, padx=10, pady=5)
        
        graphs = [
            ("📊 Âge", "histogram_age"),
            ("💰 Revenu", "histogram_revenu"),
            ("📦 Boxplot", "boxplot"),
            ("🗺️ Régions", "bar_region"),
            ("🥧 Sexe", "pie_sexe"),
            ("🎯 Âge/Revenu", "scatter"),
        ]
        
        for i, (label, graph_type) in enumerate(graphs):
            btn = ttk.Button(
                graph_frame,
                text=label,
                command=lambda gt=graph_type: self.show_graph(gt),
                width=15
            )
            btn.grid(row=i//3, column=i%3, padx=3, pady=3, sticky="ew")
        
        # Zone de graphique avec MEILLEUR layout
        canvas_frame = ttk.Labelframe(self, text="Graphique", padding=2)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        canvas_frame.columnconfigure(0, weight=1)
        canvas_frame.rowconfigure(0, weight=1)
        
        self.graph_canvas_frame = ttk.Frame(canvas_frame)
        self.graph_canvas_frame.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)
        self.graph_canvas_frame.columnconfigure(0, weight=1)
        self.graph_canvas_frame.rowconfigure(0, weight=1)
        
        # Label de statut
        self.status_label = ttk.Label(
            self.graph_canvas_frame,
            text="Sélectionnez un graphique...",
            font=("Segoe UI", 11),
            justify=tk.CENTER,
            background="#f0f0f0"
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
