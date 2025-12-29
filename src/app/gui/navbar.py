"""Barre de navigation latérale

Fournit des boutons pour naviguer entre les pages principales,
y compris la page `clients` (CRUD).
"""

import tkinter as tk
import ttkbootstrap as ttk


class Navbar(ttk.Frame):
    """Barre latérale simple avec boutons de navigation."""

    def __init__(self, parent, on_nav_click, **kwargs):
        super().__init__(parent, **kwargs)
        self.on_nav_click = on_nav_click
        self._create_widgets()

    def _create_widgets(self):
        # Logo / en-tête
        header = ttk.Label(self, text="SIGASC", font=("Segoe UI", 14, "bold"))
        header.pack(pady=(10, 8), padx=8)

        # Boutons de navigation (ID, libellé)
        pages = [
            ("dashboard", "Dashboard"),
            ("clients", "👥 Clients"),
            ("import", "Import"),
            ("audit", "Audit"),
            ("analysis", "Analyse"),
            ("visualization", "Visualisations"),
            ("scoring", "Scoring"),
            ("export", "Export"),
            ("settings", "Paramètres"),
        ]

        for pid, label in pages:
            btn = ttk.Button(self, text=label, command=lambda p=pid: self.on_nav_click(p), width=20)
            btn.pack(fill=tk.X, padx=8, pady=4)

        # Spacer
        spacer = ttk.Label(self, text="", bootstyle="secondary")
        spacer.pack(expand=True, fill=tk.BOTH)

        # Quitter
        quit_btn = ttk.Button(self, text="Quitter", command=self._on_quit, width=20)
        quit_btn.pack(padx=8, pady=8)

    def _on_quit(self):
        # Envoie un événement de fermeture via la racine
        root = self.winfo_toplevel()
        root.quit()
