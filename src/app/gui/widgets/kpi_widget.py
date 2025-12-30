"""
KPI Widget - Affichage des indicateurs clés
Cartes, chiffres, jauge de risque
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Optional
from src.app.gui import theme


class KPICard(ttk.Frame):
    """
    Widget de carte KPI
    Affiche: titre, valeur, sous-titre, couleur
    """
    
    def __init__(self, parent, title: str, value: str, subtitle: str = "", 
                 color: str = theme.PRIMARY, **kwargs):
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
        """Crée les widgets internes avec design moderne, coloré et OMBRE RÉELLE avec Canvas"""
        
        # Container pour l'ombre avec Canvas
        shadow_container = tk.Frame(self, bg=theme.BACKGROUND)
        shadow_container.pack(fill=tk.BOTH, expand=True)
        
        # Canvas pour dessiner l'ombre
        shadow_canvas = tk.Canvas(
            shadow_container,
            bg=theme.BACKGROUND,
            highlightthickness=0,
            borderwidth=0
        )
        shadow_canvas.pack(fill=tk.BOTH, expand=True)
        
        shadow_depth = 6
        
        def draw_shadows(event=None):
            """Dessine les ombres sur le canvas"""
            shadow_canvas.delete("shadow")
            width = shadow_canvas.winfo_width()
            height = shadow_canvas.winfo_height()
            
            if width > 0 and height > 0:
                for i in range(shadow_depth):
                    offset = i + 1
                    alpha = max(0.04, 0.16 - (i * 0.02))
                    gray_value = min(200, int(140 * alpha))
                    shadow_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
                    
                    shadow_canvas.create_rectangle(
                        offset, offset,
                        width - shadow_depth + offset,
                        height - shadow_depth + offset,
                        fill=shadow_color,
                        outline="",
                        tags="shadow"
                    )
        
        shadow_canvas.bind("<Configure>", draw_shadows)
        
        # Container principal avec ombre (créé comme fenêtre sur canvas)
        card_container = tk.Frame(
            shadow_canvas,
            bg=theme.SURFACE,
            relief=tk.FLAT,
            borderwidth=1,
            highlightbackground=theme.BORDER_COLOR,
            highlightthickness=1
        )
        
        def position_card(event=None):
            shadow_canvas.update_idletasks()
            shadow_canvas.delete("card_widget")
            width = max(1, shadow_canvas.winfo_width() - (shadow_depth * 2))
            height = max(1, shadow_canvas.winfo_height() - (shadow_depth * 2))
            if width > 0 and height > 0:
                shadow_canvas.create_window(
                    shadow_depth, shadow_depth,
                    width=width,
                    height=height,
                    anchor="nw",
                    window=card_container,
                    tags="card_widget"
                )
        
        shadow_canvas.bind("<Configure>", position_card)
        
        # Cadre supérieur avec couleur d'accent plus épais
        top_frame = tk.Frame(card_container, bg=self.color, height=6)
        top_frame.pack(fill=tk.X)
        
        # Cadre principal avec fond blanc et bordure
        main_frame = tk.Frame(
            card_container, 
            bg=theme.SURFACE,
            relief=tk.FLAT,
            borderwidth=1,
            highlightbackground=theme.BORDER_COLOR,
            highlightthickness=1
        )
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        
        # Titre avec icône et couleur - BIEN VISIBLE
        title_label = tk.Label(
            main_frame,
            text=self.title_text,
            font=("Segoe UI", 11, "bold"),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN,  # Texte principal foncé pour meilleure lisibilité
        )
        title_label.pack(anchor=tk.W, pady=(0, 8))
        
        # Valeur (très gros et coloré) - BIEN VISIBLE
        value_label = tk.Label(
            main_frame,
            text=self.value_text,
            font=("Segoe UI", 32, "bold"),
            bg=theme.SURFACE,
            fg=self.color,  # Couleur vive pour la valeur
        )
        value_label.pack(anchor=tk.W, pady=(0, 6))
        
        # Sous-titre - BIEN VISIBLE
        if self.subtitle_text:
            subtitle_label = tk.Label(
                main_frame,
                text=self.subtitle_text,
                font=("Segoe UI", 10),
                bg=theme.SURFACE,
                fg=theme.TEXT_SECONDARY,  # Texte secondaire pour meilleure lisibilité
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
            "BAS": theme.RISK_LOW,
            "MOYEN": theme.RISK_MEDIUM,
            "ÉLEVÉ": theme.RISK_HIGH,
        }
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crée les widgets"""
        
        # Cadre coloré
        frame = tk.Frame(
            self,
            bg=self.color_map.get(self.risk_level, theme.SECONDARY),
            height=30,
        )
        frame.pack(fill=tk.X, padx=10, pady=5)
        
        label = tk.Label(
            frame,
            text=f"Risque Global: {self.risk_level}",
            font=("Segoe UI", 12, "bold"),
            bg=self.color_map.get(self.risk_level, theme.SECONDARY),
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
            "info": theme.INFO,
            "success": theme.SUCCESS,
            "warning": theme.WARNING,
            "danger": theme.DANGER,
        }
        
        color = colors.get(badge_type, theme.INFO)
        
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
