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
        Taille AUGMENTÉE pour voir entièrement les graphiques
        
        Args:
            parent_frame: Frame parent (optionnel)
        
        Returns:
            Tuple (width, height) en pouces
        """
        # Taille par défaut adaptative - sera ajustée selon l'espace disponible
        default_width = 8.0  # Taille raisonnable par défaut
        default_height = 6.0  # Taille raisonnable par défaut
        
        if parent_frame:
            try:
                # Forcer la mise à jour du layout
                parent_frame.update_idletasks()
                parent_frame.update()
                
                # Obtenir la taille réelle du frame
                width_px = parent_frame.winfo_width()
                height_px = parent_frame.winfo_height()
                
                # Si la taille n'est pas encore disponible, utiliser la taille par défaut augmentée
                if width_px <= 1 or height_px <= 1:
                    return (default_width, default_height)
                
                # Convertir en pouces avec DPI - utiliser 95% de l'espace disponible
                dpi = 100
                # S'adapter à l'espace disponible sans forcer de scroll
                width_inch = max(4.0, (width_px * 0.95) / dpi)
                height_inch = max(3.0, (height_px * 0.95) / dpi)
                
                return (width_inch, height_inch)
            except Exception as e:
                logger.warning(f"⚠️ Erreur calcul taille: {e}")
        
        return (default_width, default_height)
    
    def _embed_in_tkinter(self, fig: Figure, parent_frame: tk.Frame, bottom_margin: float = 0.20):
        """Intègre un graphique Matplotlib dans un frame Tkinter avec meilleur ajustement
        
        Args:
            fig: Figure Matplotlib
            parent_frame: Frame parent Tkinter
            bottom_margin: Marge en bas (par défaut 0.20 = 20%). Augmenter pour les labels inclinés (ex: 0.28 = 28%)
        """
        try:
            # Nettoyer le graphique précédent
            self._clear_previous_graph()
            
            # Effacer les enfants précédents
            for child in parent_frame.winfo_children():
                child.destroy()
            
            # Attendre que le frame soit configuré
            parent_frame.update_idletasks()
            parent_frame.update()
            
            dpi = 100
            
            # Obtenir la taille réelle du frame
            width_px = parent_frame.winfo_width()
            height_px = parent_frame.winfo_height()
            
            # Si la taille n'est pas encore disponible, attendre un peu
            if width_px <= 1 or height_px <= 1:
                parent_frame.after(100, lambda: self._embed_in_tkinter(fig, parent_frame, bottom_margin))
                return None
            
            # Calculer la taille exacte disponible - padding ZÉRO
            # Padding du frame: 0px (padding ZÉRO pour maximiser l'espace)
            available_width = width_px
            available_height = height_px
            
            # Utiliser 100% de l'espace disponible
            width_inch = max(4.0, available_width / dpi)
            height_inch = max(3.0, available_height / dpi)
            
            fig.set_size_inches(width_inch, height_inch)
            fig.set_dpi(dpi)
            
            # Désactiver constrained_layout car on va utiliser subplots_adjust manuellement
            fig.set_constrained_layout(False)
            # Ajuster manuellement les marges pour MAXIMISER l'espace avec BEAUCOUP d'espace pour le titre et les labels
            # top=0.80 signifie 20% d'espace en haut pour le titre (BEAUCOUP d'espace)
            # bottom=bottom_margin (par défaut 0.20 = 20%, peut être augmenté pour les labels inclinés)
            # left=0.15 signifie 15% d'espace à gauche pour les labels Y (BEAUCOUP d'espace)
            # right=0.96 pour laisser un peu d'espace à droite
            fig.subplots_adjust(left=0.15, right=0.96, top=0.80, bottom=bottom_margin)
            
            # Créer le canvas Matplotlib
            canvas = FigureCanvasTkAgg(fig, master=parent_frame)
            canvas.draw()
            
            # Packer avec les bons paramètres - padding minimal
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
            
            # Fonction de callback pour redimensionner - s'adapte à l'espace disponible
            # Capturer bottom_margin dans la closure
            margin_bottom = bottom_margin
            def on_resize(event=None):
                try:
                    if parent_frame and event:
                        new_width = event.width
                        new_height = event.height
                        if new_width > 50 and new_height > 50:
                            # Calculer l'espace disponible - padding ZÉRO
                            available_width = new_width
                            available_height = new_height
                            
                            width_inch = max(4.0, available_width / dpi)
                            height_inch = max(3.0, available_height / dpi)
                            
                            fig.set_size_inches(width_inch, height_inch)
                            # Réappliquer les ajustements de marges avec BEAUCOUP d'espace pour titre et labels
                            # Utiliser la même marge en bas que lors de la création initiale
                            fig.subplots_adjust(left=0.15, right=0.96, top=0.80, bottom=margin_bottom)
                            canvas.draw()
                except Exception as e:
                    logger.warning(f"⚠️ Erreur redimensionnement: {e}")
            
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
            ax.set_xlabel("Âge", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_ylabel("Nombre de clients", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_title("Distribution des âges", fontsize=16, fontweight="bold", pad=25)  # Plus d'espace pour le titre
            ax.grid(axis="y", alpha=0.3)
            ax.tick_params(labelsize=11)  # Taille des ticks augmentée
            
            # Le layout sera géré par _embed_in_tkinter
            fig.set_constrained_layout(False)
            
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
            ax.set_xlabel("Revenu (€)", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_ylabel("Nombre de clients", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_title("Distribution des revenus", fontsize=16, fontweight="bold", pad=20)  # Encore plus grand et plus d'espace
            ax.grid(axis="y", alpha=0.3)
            ax.tick_params(labelsize=10)  # Augmenter la taille des ticks
            
            # Le layout sera géré par _embed_in_tkinter
            fig.set_constrained_layout(False)
            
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
            ax.set_ylabel("Revenu (€)", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_title("Revenus par sexe", fontsize=16, fontweight="bold", pad=25)  # Plus d'espace pour le titre
            ax.grid(axis="y", alpha=0.3)
            ax.tick_params(labelsize=11)  # Taille des ticks augmentée
            
            # Le layout sera géré par _embed_in_tkinter
            fig.set_constrained_layout(False)
            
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
            # Labels des régions TRÈS VISIBLES avec rotation et espacement
            # Rotation à 45° avec ha="right" et fontsize augmenté pour meilleure lisibilité
            ax.set_xticklabels(regions, rotation=45, ha="right", fontsize=13, fontweight="bold")  # Très visible et en gras
            ax.set_ylabel("Nombre de clients", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_title("Clients par région (top 6)", fontsize=16, fontweight="bold", pad=25)  # Plus d'espace pour le titre
            ax.grid(axis="y", alpha=0.3)
            ax.tick_params(labelsize=11, axis='x', pad=8)  # Taille des ticks augmentée avec padding pour les labels X
            ax.tick_params(labelsize=11, axis='y')  # Taille des ticks pour l'axe Y
            
            # Le layout sera géré par _embed_in_tkinter
            fig.set_constrained_layout(False)
            
            if parent_frame:
                # Pour ce graphique spécifique, utiliser plus d'espace en bas pour les labels inclinés
                self._embed_in_tkinter(fig, parent_frame, bottom_margin=0.28)  # 28% d'espace en bas pour les labels
            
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

            # Appliquer les tailles de police aux labels et autopct - AUGMENTÉES pour meilleure visibilité
            for txt in texts:
                try:
                    txt.set_fontsize(11)  # Augmenté de 9 à 11
                except Exception:
                    pass
            for atxt in autotexts:
                try:
                    atxt.set_fontsize(10)  # Augmenté de 8 à 10
                except Exception:
                    pass
            ax.set_title("Distribution par sexe", fontsize=16, fontweight="bold", pad=25)  # Plus d'espace pour le titre
            
            # Le layout sera géré par _embed_in_tkinter
            fig.set_constrained_layout(False)
            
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
            
            ax.set_xlabel("Âge", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_ylabel("Revenu (€)", fontsize=14, fontweight="bold", labelpad=12)  # Très visible avec espacement
            ax.set_title("Relation Âge vs Revenu", fontsize=16, fontweight="bold", pad=25)  # Plus d'espace pour le titre
            ax.legend(fontsize=11, loc='upper left')  # Légende plus visible
            ax.grid(alpha=0.3)
            ax.tick_params(labelsize=11)  # Taille des ticks augmentée
            
            # Le layout sera géré par _embed_in_tkinter
            fig.set_constrained_layout(False)
            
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
