"""
Visualizer - Visualisations avec Matplotlib
Histogrammes, boxplots, heatmaps, scatter plots
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import numpy as np
import tkinter as tk
from typing import Optional, Tuple
from src.utils.logger import setup_logger
from src.services.analytics.analyzer import Analyzer

logger = setup_logger(__name__)


class Visualizer:
    """
    Visualiseur de données pour SIGASC
    
    Responsabilités:
    - Créer histogrammes, boxplots, heatmaps, scatter plots
    - Intégrer Matplotlib dans Tkinter
    - Exporter les graphiques en images
    """
    
    def __init__(self, analyzer: Analyzer):
        """
        Initialise le Visualizer
        
        Args:
            analyzer: Analyzer pour les données
        """
        self.analyzer = analyzer
        self.figures = {}
        self.current_canvas = None
        self.current_figure = None
        logger.info("✓ Visualizer initialisé")
    
    def _get_figure_size(self, parent_frame: tk.Frame = None) -> Tuple[float, float]:
        """
        Calcule la taille de figure adaptée au frame parent
        
        Args:
            parent_frame: Frame parent (optionnel)
        
        Returns:
            Tuple (width, height) en pouces
        """
        # Taille par défaut conservatrice
        default_width = 6.5
        default_height = 4.0
        
        if parent_frame:
            try:
                # Forcer la mise à jour du layout
                parent_frame.update_idletasks()
                
                # Obtenir la taille réelle du frame
                width_px = parent_frame.winfo_width()
                height_px = parent_frame.winfo_height()
                
                # Si la taille n'est pas encore disponible, utiliser la taille par défaut
                if width_px <= 1 or height_px <= 1:
                    return (default_width, default_height)
                
                # Convertir en pouces avec DPI (plus conservateur avec marge de sécurité)
                dpi = 100
                # Réduire de 10% pour laisser de la marge
                width_inch = max(4.0, min(7.0, (width_px * 0.9) / dpi))
                height_inch = max(3.0, min(4.5, (height_px * 0.9) / dpi))
                
                return (width_inch, height_inch)
            except Exception as e:
                logger.warning(f"⚠️ Erreur calcul taille: {e}")
        
        return (default_width, default_height)
    
    def _embed_in_tkinter(self, fig: Figure, parent_frame: tk.Frame):
        """Intègre un graphique Matplotlib dans un frame Tkinter"""
        try:
            # Nettoyer le graphique précédent
            self._clear_previous_graph()
            
            # Effacer les enfants précédents
            for child in parent_frame.winfo_children():
                child.destroy()
            
            # Utiliser une taille fixe raisonnable qui s'adaptera au frame
            # La taille sera ajustée après que le canvas soit créé
            dpi = 100
            default_width = 6.0
            default_height = 4.0
            
            # Ajuster la taille de la figure au frame
            if parent_frame:
                try:
                    # Forcer la mise à jour du layout
                    parent_frame.update_idletasks()
                    parent_frame.update()
                    
                    # Obtenir la taille réelle du frame
                    width_px = parent_frame.winfo_width()
                    height_px = parent_frame.winfo_height()
                    
                    # Si la taille est valide, l'utiliser avec une marge importante
                    if width_px > 10 and height_px > 10:
                        # Réduire de 20% pour laisser beaucoup de marge
                        width_inch = max(4.0, min(6.5, (width_px * 0.80) / dpi))
                        height_inch = max(3.0, min(4.5, (height_px * 0.80) / dpi))
                        fig.set_size_inches(width_inch, height_inch)
                    else:
                        # Utiliser la taille par défaut
                        fig.set_size_inches(default_width, default_height)
                except Exception as e:
                    logger.warning(f"⚠️ Erreur ajustement taille: {e}")
                    fig.set_size_inches(default_width, default_height)
            else:
                fig.set_size_inches(default_width, default_height)
            
            fig.set_dpi(dpi)
            
            # Utiliser constrained_layout pour un meilleur ajustement
            fig.set_constrained_layout(True)
            
            # Créer le canvas Matplotlib
            canvas = FigureCanvasTkAgg(fig, master=parent_frame)
            canvas.draw()
            
            # Packer avec les bons paramètres
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
            
            # Fonction de callback pour redimensionner si nécessaire
            def on_resize(event=None):
                try:
                    if parent_frame and event:
                        new_width = event.width
                        new_height = event.height
                        if new_width > 10 and new_height > 10:
                            width_inch = max(4.0, min(6.5, (new_width * 0.80) / dpi))
                            height_inch = max(3.0, min(4.5, (new_height * 0.80) / dpi))
                            fig.set_size_inches(width_inch, height_inch)
                            canvas.draw()
                except:
                    pass
            
            # Lier l'événement de redimensionnement
            canvas.get_tk_widget().bind('<Configure>', on_resize)
            
            # Stocker les références
            self.current_canvas = canvas
            self.current_figure = fig
            
            logger.info("✓ Graphique intégré à Tkinter")
            return canvas
        except Exception as e:
            logger.error(f"❌ Erreur intégration Tkinter: {e}")
            return None
    
    def _clear_previous_graph(self):
        """Nettoie le graphique précédent"""
        try:
            if self.current_figure:
                plt.close(self.current_figure)
                self.current_figure = None
            self.current_canvas = None
        except Exception as e:
            logger.warning(f"⚠️ Erreur nettoyage graphique précédent: {e}")

    # ============================================================================
    # HISTOGRAMMES
    # ============================================================================

    def plot_histogram_age(self, parent_frame: tk.Frame = None) -> Figure:
        """Crée un histogramme des âges"""
        try:
            df = self.analyzer.get_clients_dataframe()
            
            if df.empty:
                logger.warning("DataFrame vide")
                return None
            
            plt.close('all')
            
            # Taille adaptative
            figsize = self._get_figure_size(parent_frame)
            fig, ax = plt.subplots(figsize=figsize, dpi=100)
            
            ax.hist(df["age"], bins=min(12, len(df)), color="steelblue", edgecolor="black", alpha=0.7)
            ax.set_xlabel("Âge", fontsize=9)
            ax.set_ylabel("Nombre de clients", fontsize=9)
            ax.set_title("Distribution des âges", fontsize=11, fontweight="bold")
            ax.grid(axis="y", alpha=0.3)
            
            # Utiliser constrained_layout au lieu de tight_layout
            fig.set_constrained_layout(True)
            
            if parent_frame:
                self._embed_in_tkinter(fig, parent_frame)
            
            logger.info("✓ Histogramme âge créé")
            return fig
        except Exception as e:
            logger.error(f"❌ Erreur histogramme âge: {e}")
            return None

    def plot_histogram_revenu(self, parent_frame: tk.Frame = None) -> Figure:
        """Crée un histogramme des revenus"""
        try:
            df = self.analyzer.get_clients_dataframe()
            
            if df.empty:
                logger.warning("DataFrame vide")
                return None
            
            plt.close('all')
            
            # Taille adaptative
            figsize = self._get_figure_size(parent_frame)
            fig, ax = plt.subplots(figsize=figsize, dpi=100)
            
            ax.hist(df["revenu"], bins=min(15, len(df)), color="seagreen", edgecolor="black", alpha=0.7)
            ax.set_xlabel("Revenu (€)", fontsize=9)
            ax.set_ylabel("Nombre de clients", fontsize=9)
            ax.set_title("Distribution des revenus", fontsize=11, fontweight="bold")
            ax.grid(axis="y", alpha=0.3)
            
            fig.set_constrained_layout(True)
            
            if parent_frame:
                self._embed_in_tkinter(fig, parent_frame)
            
            logger.info("✓ Histogramme revenu créé")
            return fig
        except Exception as e:
            logger.error(f"❌ Erreur histogramme revenu: {e}")
            return None

    # ============================================================================
    # BOXPLOTS
    # ============================================================================

    def plot_boxplot_revenu_by_sexe(self, parent_frame: tk.Frame = None) -> Figure:
        """Crée un boxplot revenu par sexe"""
        try:
            df = self.analyzer.get_clients_dataframe()
            
            if df.empty:
                logger.warning("DataFrame vide")
                return None
            
            plt.close('all')
            
            # Taille adaptative
            figsize = self._get_figure_size(parent_frame)
            fig, ax = plt.subplots(figsize=figsize, dpi=100)
            
            sexes = sorted(df["sexe"].unique())
            data = [df[df["sexe"] == sexe]["revenu"].values for sexe in sexes]
            
            # Filtrer les listes vides
            valid_data = [(d, s) for d, s in zip(data, sexes) if len(d) > 0]
            if not valid_data:
                logger.warning("Aucune donnée valide")
                return None
            
            data, sexes = zip(*valid_data)
            
            ax.boxplot(data, labels=sexes, patch_artist=True)
            ax.set_ylabel("Revenu (€)", fontsize=9)
            ax.set_title("Revenus par sexe", fontsize=11, fontweight="bold")
            ax.grid(axis="y", alpha=0.3)
            
            fig.set_constrained_layout(True)
            
            if parent_frame:
                self._embed_in_tkinter(fig, parent_frame)
            
            logger.info("✓ Boxplot créé")
            return fig
        except Exception as e:
            logger.error(f"❌ Erreur boxplot: {e}")
            return None

    # ============================================================================
    # DIAGRAMMES EN BARRES
    # ============================================================================

    def plot_bar_distribution_by_region(self, parent_frame: tk.Frame = None) -> Figure:
        """Crée un graphique en barres pour les régions"""
        try:
            dist = self.analyzer.get_distribution_by_region()
            
            if not dist:
                logger.warning("Pas de données région")
                return None
            
            plt.close('all')
            
            # Taille adaptative
            figsize = self._get_figure_size(parent_frame)
            fig, ax = plt.subplots(figsize=figsize, dpi=100)
            
            # Limiter à 6 régions pour éviter le débordement
            regions = list(dist.keys())[:6]
            counts = [dist[r] for r in regions]
            
            colors = plt.cm.Set3(np.linspace(0, 1, len(regions)))
            ax.bar(range(len(regions)), counts, color=colors, edgecolor="black", alpha=0.8)
            ax.set_xticks(range(len(regions)))
            # Rotation à 45° et ha="right" pour éviter le débordement
            ax.set_xticklabels(regions, rotation=45, ha="right", fontsize=8)
            ax.set_ylabel("Nombre de clients", fontsize=9)
            ax.set_title("Clients par région (top 6)", fontsize=11, fontweight="bold")
            ax.grid(axis="y", alpha=0.3)
            
            # Utiliser constrained_layout pour un meilleur ajustement
            fig.set_constrained_layout(True)
            
            if parent_frame:
                self._embed_in_tkinter(fig, parent_frame)
            
            logger.info("✓ Graphique région créé")
            return fig
        except Exception as e:
            logger.error(f"❌ Erreur graphique région: {e}")
            return None

    def plot_pie_distribution_by_sexe(self, parent_frame: tk.Frame = None) -> Figure:
        """Crée un diagramme circulaire pour le sexe"""
        try:
            dist = self.analyzer.get_distribution_by_sexe()
            
            if not dist:
                logger.warning("Pas de données sexe")
                return None
            
            plt.close('all')
            
            # Taille adaptative (carré pour pie chart)
            figsize = self._get_figure_size(parent_frame)
            # Garder un ratio carré pour le pie chart
            min_size = min(figsize[0], figsize[1])
            figsize = (min_size, min_size)
            
            fig, ax = plt.subplots(figsize=figsize, dpi=100)
            
            labels = list(dist.keys())
            sizes = list(dist.values())
            colors = ["#3498db", "#e74c3c", "#95a5a6", "#f39c12"]
            
            # `Axes.pie` does not accept `fontsize` kwarg — set sizes on returned text objects
            wedges, texts, autotexts = ax.pie(
                sizes,
                labels=labels,
                colors=colors[:len(labels)],
                autopct="%1.1f%%",
                startangle=90,
            )

            # Appliquer les tailles de police aux labels et autopct
            for txt in texts:
                try:
                    txt.set_fontsize(9)
                except Exception:
                    pass
            for atxt in autotexts:
                try:
                    atxt.set_fontsize(8)
                except Exception:
                    pass
            ax.set_title("Distribution par sexe", fontsize=11, fontweight="bold")
            
            fig.set_constrained_layout(True)
            
            if parent_frame:
                self._embed_in_tkinter(fig, parent_frame)
            
            logger.info("✓ Diagramme créé")
            return fig
        except Exception as e:
            logger.error(f"❌ Erreur diagramme: {e}")
            return None

    # ============================================================================
    # SCATTER PLOTS
    # ============================================================================

    def plot_scatter_age_vs_revenu(self, parent_frame: tk.Frame = None) -> Figure:
        """Crée un scatter plot âge vs revenu"""
        try:
            df = self.analyzer.get_clients_dataframe()
            
            if df.empty:
                logger.warning("DataFrame vide")
                return None
            
            plt.close('all')
            
            # Taille adaptative
            figsize = self._get_figure_size(parent_frame)
            fig, ax = plt.subplots(figsize=figsize, dpi=100)
            
            colors = {"M": "#3498db", "F": "#e74c3c", "Autre": "#95a5a6"}
            
            for sexe in sorted(df["sexe"].unique()):
                mask = df["sexe"] == sexe
                if mask.sum() > 0:
                    ax.scatter(
                        df[mask]["age"],
                        df[mask]["revenu"],
                        label=sexe,
                        alpha=0.6,
                        s=80,
                        color=colors.get(sexe, "#3498db")
                    )
            
            ax.set_xlabel("Âge", fontsize=9)
            ax.set_ylabel("Revenu (€)", fontsize=9)
            ax.set_title("Relation Âge vs Revenu", fontsize=11, fontweight="bold")
            ax.legend(fontsize=9, loc='upper left')
            ax.grid(alpha=0.3)
            
            fig.set_constrained_layout(True)
            
            if parent_frame:
                self._embed_in_tkinter(fig, parent_frame)
            
            logger.info("✓ Scatter plot créé")
            return fig
        except Exception as e:
            logger.error(f"❌ Erreur scatter plot: {e}")
            return None

    # ============================================================================
    # EXPORT
    # ============================================================================

    def save_figure(self, fig: Figure, filepath: str) -> bool:
        """Sauvegarde une figure en image"""
        try:
            fig.savefig(filepath, dpi=300, bbox_inches="tight")
            logger.info(f"✓ Graphique sauvegardé: {filepath}")
            return True
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde graphique: {e}")
            return False
