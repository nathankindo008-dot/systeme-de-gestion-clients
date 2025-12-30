"""
Widgets personnalisés pour SIGASC
Composants réutilisables (tables, filtres, etc.)
"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui import theme


class StatusBar(ttk.Frame):
    """
    Barre de statut personnalisée avec fond bleu clair
    Affiche les infos: nb clients, transactions, scores
    """
    
    def __init__(self, parent):
        super().__init__(parent, relief=tk.SUNKEN, padding=8)
        
        # Container avec fond bleu clair
        container = tk.Frame(self, bg=theme.PRIMARY_VERY_LIGHT)
        container.pack(fill=tk.BOTH, expand=True)
        
        self.status_label = tk.Label(
            container, 
            text="Prêt", 
            bg=theme.PRIMARY_VERY_LIGHT,
            fg=theme.TEXT_MAIN,
            font=("Segoe UI", 10, "bold")
        )
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.stats_label = tk.Label(
            container, 
            text="Clients: 0 | Transactions: 0 | Scores: 0", 
            bg=theme.PRIMARY_VERY_LIGHT,
            fg=theme.PRIMARY_DARK,
            font=("Segoe UI", 10, "bold")
        )
        self.stats_label.pack(side=tk.RIGHT, padx=5)
    
    def set_status(self, message: str):
        """Met à jour le message de statut"""
        self.status_label.config(text=message)
    
    def set_stats(self, nb_clients: int, nb_transactions: int, nb_scores: int):
        """Met à jour les statistiques"""
        text = f"Clients: {nb_clients} | Transactions: {nb_transactions} | Scores: {nb_scores}"
        self.stats_label.config(text=text)


class SimpleTable(ttk.Frame):
    """
    Table simple pour afficher des données
    """
    
    def __init__(self, parent, columns: list, height: int = 10):
        super().__init__(parent)
        
        self.columns = columns
        self.tree = ttk.Treeview(self, columns=columns, height=height, show="headings")
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def insert_row(self, values: list):
        """Insère une ligne"""
        self.tree.insert("", tk.END, values=values)
    
    def clear(self):
        """Efface toutes les lignes"""
        for item in self.tree.get_children():
            self.tree.delete(item)


class LoadingOverlay:
    """Overlay modal simple affichant un spinner durant les opérations longues."""

    def __init__(self, parent, text: str = "Chargement..."):
        self.parent = parent
        self._toplevel = None
        self.text = text

    def show(self):
        if self._toplevel:
            return
        self._toplevel = tk.Toplevel(self.parent)
        self._toplevel.transient(self.parent)
        self._toplevel.grab_set()
        self._toplevel.overrideredirect(True)
        # center over parent
        self._toplevel.geometry(f"{self.parent.winfo_width()}x{self.parent.winfo_height()}+{self.parent.winfo_rootx()}+{self.parent.winfo_rooty()}")

        frame = ttk.Frame(self._toplevel, padding=20, bootstyle="secondary")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        label = ttk.Label(frame, text=self.text, font=("Segoe UI", 12), bootstyle="primary")
        label.pack(pady=(0, 8))

        pb = ttk.Progressbar(frame, mode="indeterminate", bootstyle="info")
        pb.pack(fill=tk.X)
        pb.start(10)

        # ensure redraw
        self._toplevel.update()

    def hide(self):
        try:
            if self._toplevel:
                self._toplevel.grab_release()
                self._toplevel.destroy()
                self._toplevel = None
        except Exception:
            pass
