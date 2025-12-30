"""
Modern Components - Composants UI modernes style HTML/CSS
Cartes avec ombres RÉELLES, sections stylisées, layouts en grille
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Optional, Callable
from src.app.gui.theme import *


def create_shadow(parent, shadow_depth: int = 4, shadow_color: str = "#00000015"):
    """
    Crée une ombre réelle en superposant plusieurs frames avec transparence
    Retourne un frame container pour l'ombre
    """
    shadow_container = tk.Frame(parent, bg=BACKGROUND)
    
    # Créer plusieurs couches d'ombre pour un effet réaliste
    shadow_layers = []
    for i in range(shadow_depth):
        alpha = 0.05 - (i * 0.01)  # Décroissance de l'opacité
        if alpha < 0:
            alpha = 0.01
        
        # Convertir l'alpha en couleur hex (approximation)
        shadow_frame = tk.Frame(
            shadow_container,
            bg=shadow_color,
            relief=tk.FLAT
        )
        shadow_layers.append(shadow_frame)
    
    return shadow_container, shadow_layers


class ModernCard(ttk.Frame):
    """
    Carte moderne avec OMBRE RÉELLE et bordure arrondie
    Style moderne inspiré de Material Design / Bootstrap avec couleurs vives
    """
    
    def __init__(self, parent, title: str = "", padding: int = 20, 
                 bg_color: str = SURFACE, border_color: str = BORDER_COLOR,
                 shadow_depth: int = 6, **kwargs):
        super().__init__(parent, **kwargs)
        self.title_text = title
        self.padding = padding
        self.bg_color = bg_color
        self.border_color = border_color
        self.shadow_depth = shadow_depth
        
        # Container pour l'ombre (fond transparent)
        self.shadow_container = tk.Frame(self, bg=BACKGROUND)
        self.shadow_container.pack(fill=tk.BOTH, expand=True)
        
        # Créer les couches d'ombre
        self._create_shadow_layers()
        
        # Container principal avec fond blanc et bordure visible
        # Créé comme une fenêtre sur le canvas pour être au-dessus de l'ombre
        self.container = tk.Frame(
            self.shadow_canvas,
            bg=bg_color,
            relief=tk.FLAT,
            borderwidth=1,
            highlightbackground=border_color,
            highlightthickness=1
        )
        
        # Fonction pour positionner le container sur le canvas
        def position_container(event=None):
            self.shadow_canvas.update_idletasks()
            self.shadow_canvas.delete("widget_container")
            width = max(1, self.shadow_canvas.winfo_width() - (shadow_depth * 2))
            height = max(1, self.shadow_canvas.winfo_height() - (shadow_depth * 2))
            if width > 0 and height > 0:
                self.shadow_canvas.create_window(
                    shadow_depth, shadow_depth,
                    width=width,
                    height=height,
                    anchor="nw",
                    window=self.container,
                    tags="widget_container"
                )
        
        self.shadow_canvas.bind("<Configure>", position_container)
        
        # Header si titre fourni
        if title:
            self._create_header()
        
        # Zone de contenu
        self.content_frame = tk.Frame(self.container, bg=bg_color)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=padding, pady=padding)
    
    def _create_shadow_layers(self):
        """Crée les couches d'ombre superposées avec Canvas pour un effet réaliste et TRÈS VISIBLE"""
        # Utiliser Canvas pour dessiner les ombres de manière précise
        canvas = tk.Canvas(
            self.shadow_container,
            bg=BACKGROUND,
            highlightthickness=0,
            borderwidth=0
        )
        canvas.pack(fill=tk.BOTH, expand=True)
        
        def draw_shadows(event=None):
            """Dessine les ombres sur le canvas"""
            canvas.delete("shadow")
            width = canvas.winfo_width()
            height = canvas.winfo_height()
            
            if width > 0 and height > 0:
                # Dessiner plusieurs couches d'ombre pour un effet réaliste
                for i in range(self.shadow_depth):
                    offset = i + 1
                    # Opacité décroissante
                    alpha = max(0.04, 0.18 - (i * 0.02))
                    # Gris plus visible
                    gray_value = min(200, int(140 * alpha))
                    shadow_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
                    
                    # Dessiner un rectangle d'ombre avec offset
                    canvas.create_rectangle(
                        offset, offset,
                        width - self.shadow_depth + offset,
                        height - self.shadow_depth + offset,
                        fill=shadow_color,
                        outline="",
                        tags="shadow"
                    )
        
        canvas.bind("<Configure>", draw_shadows)
        self.shadow_canvas = canvas
    
    def _create_header(self):
        """Crée l'en-tête de la carte avec style moderne"""
        header = tk.Frame(self.container, bg=self.bg_color, height=55)
        header.pack(fill=tk.X, padx=self.padding, pady=(self.padding, 0))
        
        title_label = tk.Label(
            header,
            text=self.title_text,
            font=("Segoe UI", 15, "bold"),
            bg=self.bg_color,
            fg=PRIMARY_DARK,  # Titre en bleu foncé pour meilleure lisibilité
            anchor="w"
        )
        title_label.pack(side=tk.LEFT, fill=tk.X)
        
        # Séparateur sous le titre avec couleur plus visible
        sep = tk.Frame(header, bg=BORDER_COLOR, height=2)
        sep.pack(fill=tk.X, pady=(12, 0))
    
    def get_content_frame(self):
        """Retourne le frame de contenu pour y ajouter des widgets"""
        return self.content_frame
    
    def get_content_frame(self):
        """Retourne le frame de contenu pour y ajouter des widgets"""
        return self.content_frame


class ModernSection(tk.Frame):
    """
    Section moderne avec titre et contenu stylisé et coloré
    """
    
    def __init__(self, parent, title: str = "", icon: str = "",
                 description: str = "", **kwargs):
        # Utiliser tk.Frame ici pour pouvoir gérer directement bg (ttk ne supporte pas -bg)
        super().__init__(parent, bg=BACKGROUND, **kwargs)
        
        # Header de section avec fond coloré
        header_frame = tk.Frame(self, bg=BACKGROUND)
        header_frame.pack(fill=tk.X, padx=0, pady=(0, 20))
        
        # Titre avec icône (plus grand et coloré)
        title_frame = tk.Frame(header_frame, bg=BACKGROUND)
        title_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        if icon:
            icon_label = tk.Label(
                title_frame,
                text=icon,
                font=("Segoe UI", 28),
                bg=BACKGROUND,
                fg=PRIMARY
            )
            icon_label.pack(side=tk.LEFT, padx=(0, 15))
        
        title_label = tk.Label(
            title_frame,
            text=title,
            font=("Segoe UI", 26, "bold"),
            bg=BACKGROUND,
            fg=PRIMARY_DARK  # Titre en bleu foncé pour meilleure lisibilité
        )
        title_label.pack(side=tk.LEFT)
        
        # Description avec style amélioré et texte bien visible
        if description:
            desc_label = tk.Label(
                self,
                text=description,
                font=("Segoe UI", 12),
                bg=BACKGROUND,
                fg=TEXT_MAIN,  # Texte principal foncé pour meilleure lisibilité
                wraplength=900,
                justify=tk.LEFT
            )
            desc_label.pack(fill=tk.X, pady=(8, 25))
        
        # Contenu
        self.content_frame = tk.Frame(self, bg=BACKGROUND)
        self.content_frame.pack(fill=tk.BOTH, expand=True)
    
    def get_content_frame(self):
        """Retourne le frame de contenu"""
        return self.content_frame


class ModernButton(ttk.Button):
    """
    Bouton moderne avec style amélioré
    """
    
    def __init__(self, parent, text: str = "", icon: str = "", 
                 style: str = "primary", size: str = "normal",
                 command: Optional[Callable] = None, **kwargs):
        
        # Construire le texte avec icône
        display_text = f"{icon} {text}" if icon else text
        
        # Styles de taille
        size_config = {
            "small": {"width": 15, "font": ("Segoe UI", 9)},
            "normal": {"width": 20, "font": ("Segoe UI", 10)},
            "large": {"width": 30, "font": ("Segoe UI", 12, "bold")}
        }
        
        config = size_config.get(size, size_config["normal"])
        
        # Bootstyle mapping
        bootstyle_map = {
            "primary": "primary",
            "success": "success",
            "warning": "warning",
            "danger": "danger",
            "info": "info",
            "secondary": "secondary"
        }
        
        super().__init__(
            parent,
            text=display_text,
            command=command,
            width=config["width"],
            bootstyle=bootstyle_map.get(style, "primary"),
            **kwargs
        )


class ActionBar(ttk.Frame):
    """
    Barre d'actions moderne avec boutons alignés
    """
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.buttons = []
    
    def add_button(self, text: str, icon: str = "", style: str = "primary",
                   command: Optional[Callable] = None, size: str = "normal"):
        """Ajoute un bouton à la barre"""
        btn = ModernButton(
            self,
            text=text,
            icon=icon,
            style=style,
            size=size,
            command=command
        )
        btn.pack(side=tk.LEFT, padx=8, pady=5)
        self.buttons.append(btn)
        return btn
    
    def add_separator(self):
        """Ajoute un séparateur visuel"""
        sep = ttk.Separator(self, orient=tk.VERTICAL)
        sep.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=5)


class StatsGrid(ttk.Frame):
    """
    Grille de statistiques moderne (2x2, 3x1, etc.)
    """
    
    def __init__(self, parent, columns: int = 2, **kwargs):
        super().__init__(parent, **kwargs)
        self.columns = columns
        self.current_row = 0
        self.current_col = 0
        
        # Configurer la grille
        for i in range(columns):
            self.columnconfigure(i, weight=1, uniform="equal")
    
    def add_stat_card(self, widget, row: Optional[int] = None, 
                      col: Optional[int] = None, **grid_kwargs):
        """Ajoute une carte de statistique à la grille"""
        if row is None:
            row = self.current_row
        if col is None:
            col = self.current_col
        
        widget.grid(
            row=row,
            column=col,
            sticky="nsew",
            padx=8,
            pady=8,
            **grid_kwargs
        )
        
        # Mettre à jour la position
        self.current_col += 1
        if self.current_col >= self.columns:
            self.current_col = 0
            self.current_row += 1


class FilterBar(ttk.Frame):
    """
    Barre de filtres moderne avec labels et combos stylisés et colorés
    """
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.filters = {}
        
        # Container avec fond bleu clair et bordure
        self.container = tk.Frame(
            self, 
            bg=PRIMARY_VERY_LIGHT,  # Fond bleu très clair
            relief=tk.FLAT,
            borderwidth=1,
            highlightbackground=PRIMARY_LIGHT,
            highlightthickness=1
        )
        self.container.pack(fill=tk.X, padx=0, pady=0)
        
        inner = tk.Frame(self.container, bg=PRIMARY_VERY_LIGHT)
        inner.pack(fill=tk.X, padx=18, pady=15)
        self.inner = inner
    
    def add_filter(self, label: str, values: list, default: str = "",
                   width: int = 20, callback: Optional[Callable] = None):
        """Ajoute un filtre avec style amélioré"""
        # Label avec couleur bleue et texte bien visible
        label_widget = tk.Label(
            self.inner,
            text=label + ":",
            font=("Segoe UI", 11, "bold"),
            bg=PRIMARY_VERY_LIGHT,
            fg=PRIMARY_DARK  # Label en bleu foncé pour meilleure lisibilité
        )
        label_widget.pack(side=tk.LEFT, padx=(0, 10))
        
        # Combobox avec style amélioré
        combo = ttk.Combobox(
            self.inner,
            values=values,
            state="readonly",
            width=width,
            bootstyle="primary"  # Style primaire pour plus de visibilité
        )
        combo.set(default if default else values[0] if values else "")
        combo.pack(side=tk.LEFT, padx=(0, 25))
        
        if callback:
            combo.bind("<<ComboboxSelected>>", lambda e: callback())
        
        self.filters[label] = combo
        return combo


class ModernTable(ttk.Frame):
    """
    Table moderne avec en-tête stylisé
    """
    
    def __init__(self, parent, columns: list, height: int = 15, **kwargs):
        super().__init__(parent, **kwargs)
        
        # Container avec carte
        card = ModernCard(self, padding=0, bg_color=SURFACE)
        card.pack(fill=tk.BOTH, expand=True)
        
        content = card.get_content_frame()
        
        # Treeview
        self.tree = ttk.Treeview(
            content,
            columns=columns,
            show="headings",
            height=height,
            bootstyle="secondary"
        )
        
        # Configurer les colonnes
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor="w")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(
            content,
            orient=tk.VERTICAL,
            command=self.tree.yview,
            bootstyle="secondary-round"
        )
        self.tree.configure(yscroll=scrollbar.set)
        
        # Pack
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def insert_row(self, values: list):
        """Insère une ligne"""
        self.tree.insert("", tk.END, values=values)
    
    def clear(self):
        """Efface toutes les lignes"""
        for item in self.tree.get_children():
            self.tree.delete(item)


class InfoBox(ttk.Frame):
    """
    Boîte d'information moderne avec icône et message coloré
    """
    
    def __init__(self, parent, message: str, type: str = "info", **kwargs):
        super().__init__(parent, **kwargs)
        
        colors = {
            "info": (INFO, INFO_LIGHT),
            "success": (SUCCESS, SUCCESS_LIGHT),
            "warning": (WARNING, WARNING_LIGHT),
            "danger": (DANGER, DANGER_LIGHT)
        }
        
        color, bg_color = colors.get(type, colors["info"])
        
        container = tk.Frame(
            self, 
            bg=bg_color, 
            relief=tk.FLAT,
            borderwidth=1,
            highlightbackground=color,
            highlightthickness=2
        )
        container.pack(fill=tk.X, padx=0, pady=8)
        
        inner = tk.Frame(container, bg=bg_color)
        inner.pack(fill=tk.X, padx=18, pady=15)
        
        # Icône plus grande
        icons = {
            "info": "ℹ️",
            "success": "✓",
            "warning": "⚠️",
            "danger": "❌"
        }
        
        icon_label = tk.Label(
            inner,
            text=icons.get(type, "ℹ️"),
            font=("Segoe UI", 18),
            bg=bg_color,
            fg=color
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 15))
        
        # Message avec style amélioré
        msg_label = tk.Label(
            inner,
            text=message,
            font=("Segoe UI", 11),
            bg=bg_color,
            fg=TEXT_MAIN,
            wraplength=800,
            justify=tk.LEFT
        )
        msg_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

