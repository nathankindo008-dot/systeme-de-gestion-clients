"""
ScrollableFrame - Frame avec scrollbar automatique
Utilisé pour toutes les vues qui nécessitent un scroll
"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui import theme


class ScrollableFrame(ttk.Frame):
    """
    Frame scrollable avec scrollbar verticale et horizontale si nécessaire
    """
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        
        # Canvas pour le scroll
        self.canvas = tk.Canvas(
            self,
            bg=theme.BACKGROUND,
            highlightthickness=0,
            borderwidth=0
        )
        
        # Scrollbar verticale
        self.v_scrollbar = ttk.Scrollbar(
            self,
            orient=tk.VERTICAL,
            command=self.canvas.yview,
            bootstyle="primary-round"
        )
        
        # Scrollbar horizontale
        self.h_scrollbar = ttk.Scrollbar(
            self,
            orient=tk.HORIZONTAL,
            command=self.canvas.xview,
            bootstyle="primary-round"
        )
        
        # Frame scrollable
        self.scrollable_frame = tk.Frame(
            self.canvas,
            bg=theme.BACKGROUND
        )
        
        # Configurer le canvas
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )
        
        self.canvas.configure(yscrollcommand=self.v_scrollbar.set)
        self.canvas.configure(xscrollcommand=self.h_scrollbar.set)
        
        # Pack les widgets
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind mousewheel (seulement quand la souris est sur le canvas)
        def _on_mousewheel(event):
            # Vérifier que l'événement vient de ce canvas ou de son contenu
            widget = event.widget
            if widget == self.canvas or widget.winfo_parent() == str(self.canvas):
                self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        self.canvas.bind("<MouseWheel>", _on_mousewheel)
        self.scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        
        # Bind pour ajuster la taille du frame scrollable
        self.canvas.bind("<Configure>", self._on_canvas_configure)
    
    def _on_canvas_configure(self, event):
        """Ajuste la largeur du frame scrollable à la taille du canvas"""
        canvas_width = event.width
        self.canvas.itemconfig(self.canvas_window, width=canvas_width)
    
    def get_content_frame(self):
        """Retourne le frame de contenu pour y ajouter des widgets"""
        return self.scrollable_frame

