"""
Shadow Helper - Fonctions utilitaires pour créer des ombres réelles et visibles
"""

import tkinter as tk
from src.app.gui.theme import BACKGROUND


def create_shadow_wrapper(parent, widget_class, shadow_depth: int = 8, **widget_kwargs):
    """
    Crée un wrapper avec ombre pour n'importe quel widget
    
    Args:
        parent: Widget parent
        widget_class: Classe du widget à wrapper (ex: tk.Frame)
        shadow_depth: Profondeur de l'ombre (nombre de pixels)
        **widget_kwargs: Arguments à passer au widget
    
    Returns:
        Tuple (shadow_container, widget_instance)
    """
    # Container pour l'ombre
    shadow_container = tk.Frame(parent, bg=BACKGROUND)
    
    # Créer les couches d'ombre avec Canvas pour un meilleur contrôle
    canvas = tk.Canvas(
        shadow_container,
        bg=BACKGROUND,
        highlightthickness=0,
        borderwidth=0
    )
    canvas.pack(fill=tk.BOTH, expand=True)
    
    # Dessiner les ombres en couches
    for i in range(shadow_depth):
        offset = i + 1
        alpha = max(0.02, 0.15 - (i * 0.015))  # Opacité décroissante
        
        # Couleur d'ombre (gris avec alpha simulé)
        gray_value = min(255, int(150 * alpha))
        shadow_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
        
        # Dessiner un rectangle d'ombre
        # On dessine sur tout le canvas mais avec offset
        canvas.create_rectangle(
            offset, offset, 
            f"100%+{offset}", f"100%+{offset}",
            fill=shadow_color,
            outline="",
            tags="shadow"
        )
    
    # Créer le widget principal
    widget_instance = widget_class(canvas, **widget_kwargs)
    
    # Créer une fenêtre sur le canvas pour le widget
    def update_widget_position(event=None):
        canvas.update_idletasks()
        x = shadow_depth
        y = shadow_depth
        width = canvas.winfo_width() - (shadow_depth * 2)
        height = canvas.winfo_height() - (shadow_depth * 2)
        if width > 0 and height > 0:
            canvas.create_window(
                x, y,
                width=width,
                height=height,
                anchor="nw",
                window=widget_instance,
                tags="widget"
            )
    
    canvas.bind("<Configure>", update_widget_position)
    
    return shadow_container, widget_instance


def add_shadow_to_frame(frame, shadow_depth: int = 6):
    """
    Ajoute une ombre à un frame existant en créant un wrapper
    
    Args:
        frame: Le frame auquel ajouter l'ombre
        shadow_depth: Profondeur de l'ombre
    """
    parent = frame.master
    # Sauvegarder les options de pack/grid
    pack_info = frame.pack_info() if frame.winfo_manager() == "pack" else None
    grid_info = frame.grid_info() if frame.winfo_manager() == "grid" else None
    
    # Créer le container d'ombre
    shadow_container = tk.Frame(parent, bg=BACKGROUND)
    
    # Créer un canvas pour dessiner l'ombre
    canvas = tk.Canvas(
        shadow_container,
        bg=BACKGROUND,
        highlightthickness=0,
        borderwidth=0
    )
    canvas.pack(fill=tk.BOTH, expand=True)
    
    def draw_shadow(event=None):
        canvas.delete("shadow")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        
        if width > 0 and height > 0:
            for i in range(shadow_depth):
                offset = i + 1
                alpha = max(0.02, 0.12 - (i * 0.015))
                gray_value = min(255, int(160 * alpha))
                shadow_color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
                
                canvas.create_rectangle(
                    offset, offset,
                    width - shadow_depth + offset,
                    height - shadow_depth + offset,
                    fill=shadow_color,
                    outline="",
                    tags="shadow"
                )
    
    canvas.bind("<Configure>", draw_shadow)
    
    # Déplacer le frame dans le canvas
    frame.master = canvas
    
    # Recréer le widget dans le canvas
    def update_frame_position(event=None):
        canvas.update_idletasks()
        canvas.delete("widget_frame")
        x = shadow_depth
        y = shadow_depth
        width = max(1, canvas.winfo_width() - (shadow_depth * 2))
        height = max(1, canvas.winfo_height() - (shadow_depth * 2))
        if width > 0 and height > 0:
            canvas.create_window(
                x, y,
                width=width,
                height=height,
                anchor="nw",
                window=frame,
                tags="widget_frame"
            )
    
    canvas.bind("<Configure>", update_frame_position)
    
    # Restaurer le positionnement
    if pack_info:
        shadow_container.pack(**pack_info)
    elif grid_info:
        shadow_container.grid(**grid_info)
    
    return shadow_container

