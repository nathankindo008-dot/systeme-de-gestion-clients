"""
KPI Widget - Affichage des indicateurs clés
Cartes, chiffres, jauge de risque
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Optional


class KPICard(ttk.Frame):
    """
    Widget de carte KPI
    Affiche: titre, valeur, sous-titre, couleur
    """
    
    def __init__(self, parent, title: str, value: str, subtitle: str = "", 
                 color: str = "#3498db", **kwargs):
        """
        Crée une carte KPI
        
        Args:
            parent: Parent widget
            title: Titre du KPI
            value: Valeur à afficher
            subtitle: Sous-titre optionnel
            color: Couleur d'accent
        """
        super().__init__(parent, **kwargs)
        
        self.title_text = title
        self.value_text = value
        self.subtitle_text = subtitle
        self.color = color
        
        self.configure(height=100, relief=tk.RAISED, borderwidth=1)
        
        # Colorer le background
        self.configure(style='TFrame')
        
        # Layout
        self._create_widgets()
    
    def _create_widgets(self):
        """Crée les widgets internes"""
        
        # Cadre supérieur avec couleur
        top_frame = tk.Frame(self, bg=self.color, height=5)
        top_frame.pack(fill=tk.X)
        
        # Cadre principal
        main_frame = tk.Frame(self, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Titre
        title_label = tk.Label(
            main_frame,
            text=self.title_text,
            font=("Segoe UI", 10),
            bg="#f0f0f0",
            fg="#666",
        )
        title_label.pack(anchor=tk.W)
        
        # Valeur (gros)
        value_label = tk.Label(
            main_frame,
            text=self.value_text,
            font=("Segoe UI", 24, "bold"),
            bg="#f0f0f0",
            fg=self.color,
        )
        value_label.pack(anchor=tk.W)
        
        # Sous-titre
        if self.subtitle_text:
            subtitle_label = tk.Label(
                main_frame,
                text=self.subtitle_text,
                font=("Segoe UI", 9),
                bg="#f0f0f0",
                fg="#999",
            )
            subtitle_label.pack(anchor=tk.W)
    
    def update_value(self, new_value: str):
        """Met à jour la valeur"""
        self.value_text = new_value
        # Recreate pour mise à jour
        for child in self.winfo_children():
            child.destroy()
        self._create_widgets()


class RiskGauge(ttk.Frame):
    """
    Jauge de risque
    Affiche le niveau de risque global
    """
    
    def __init__(self, parent, risk_level: str = "BAS", **kwargs):
        """
        Crée une jauge de risque
        
        Args:
            parent: Parent widget
            risk_level: "BAS", "MOYEN", "ÉLEVÉ"
        """
        super().__init__(parent, **kwargs)
        
        self.risk_level = risk_level
        self.color_map = {
            "BAS": "#51cf66",
            "MOYEN": "#ffa500",
            "ÉLEVÉ": "#ff6b6b",
        }
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crée les widgets"""
        
        # Cadre
        frame = tk.Frame(self, bg=self.color_map.get(self.risk_level, "#95a5a6"), height=30)
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        label = tk.Label(
            frame,
            text=f"Risque Global: {self.risk_level}",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_map.get(self.risk_level, "#95a5a6"),
            fg="white",
            pady=5,
        )
        label.pack()


class BadgeWidget(tk.Frame):
    """
    Badge pour alertes/statuts
    """
    
    def __init__(self, parent, text: str, badge_type: str = "info", **kwargs):
        """
        Crée un badge
        
        Args:
            parent: Parent widget
            text: Texte du badge
            badge_type: "info", "success", "warning", "danger"
        """
        super().__init__(parent, **kwargs)
        
        colors = {
            "info": "#3498db",
            "success": "#51cf66",
            "warning": "#ffa500",
            "danger": "#ff6b6b",
        }
        
        color = colors.get(badge_type, "#3498db")
        
        badge = tk.Label(
            self,
            text=text,
            bg=color,
            fg="white",
            padx=10,
            pady=5,
            font=("Segoe UI", 9, "bold"),
            relief=tk.RAISED,
        )
        badge.pack()
