"""ClientsView - Page de gestion complète des clients (CRUD) - Version moderne"""

import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.client_form import ClientForm
from src.app.gui.widgets.client_table import ClientTable
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar, InfoBox
)
from src.app.gui import theme
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ClientsView(BaseView):
    """Page de gestion des clients avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets de la page avec design moderne et SCROLL"""
        
        # Frame scrollable
        from src.app.gui.widgets.scrollable_frame import ScrollableFrame
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        scroll_content = scroll_frame.get_content_frame()
        
        # Section principale
        main_section = ModernSection(
            scroll_content,
            title="Gestion des Clients",
            icon="👥",
            description="Ajouter, modifier ou supprimer des clients dans votre base de données"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        content = main_section.get_content_frame()
        
        # Barre d'actions moderne
        action_bar = ActionBar(content)
        action_bar.pack(fill=tk.X, pady=(0, 20))
        
        action_bar.add_button(
            "Ajouter un client",
            icon="➕",
            style="success",
            size="normal",
            command=self.show_add_form
        )
        
        action_bar.add_button(
            "Actualiser",
            icon="🔄",
            style="info",
            size="normal",
            command=self.refresh_table
        )
        
        # Carte de recherche moderne
        search_card = ModernCard(content, title="Recherche", padding=15)
        search_card.pack(fill=tk.X, pady=(0, 20))
        search_content = search_card.get_content_frame()
        
        search_frame = tk.Frame(search_content, bg=theme.SURFACE)
        search_frame.pack(fill=tk.X)
        
        tk.Label(
            search_frame,
            text="Chercher:",
            font=("Segoe UI", 10, "bold"),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._on_search)
        
        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=50,
            bootstyle="secondary"
        )
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        # Carte tableau moderne
        table_card = ModernCard(content, title="Liste des Clients", padding=15)
        table_card.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        table_content = table_card.get_content_frame()
        
        self.table = ClientTable(
            table_content,
            self.db.get_all_clients(),
            self.show_edit_form,
            self.delete_client
        )
        self.table.pack(fill=tk.BOTH, expand=True)
        
        # Carte statistiques moderne
        stats_card = ModernCard(content, title="Statistiques", padding=15)
        stats_card.pack(fill=tk.X)
        stats_content = stats_card.get_content_frame()
        
        self.stat_label = tk.Label(
            stats_content,
            text="",
            font=("Segoe UI", 11),
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN
        )
        self.stat_label.pack(anchor=tk.W)
        
        self.update_statistics()
    
    def show_add_form(self):
        """Affiche le formulaire d'ajout"""
        # Créer une fenêtre de dialogue
        dialog = tk.Toplevel(self.winfo_toplevel())
        dialog.title("Ajouter un client")
        dialog.geometry("500x600")
        dialog.resizable(False, False)
        
        form = ClientForm(
            dialog,
            lambda client: self._on_client_submitted(client, dialog),
            client=None
        )
        form.pack(fill=tk.BOTH, expand=True)
    
    def show_edit_form(self, client):
        """Affiche le formulaire d'édition"""
        # Créer une fenêtre de dialogue
        dialog = tk.Toplevel(self.winfo_toplevel())
        dialog.title("Modifier un client")
        dialog.geometry("500x600")
        dialog.resizable(False, False)
        
        form = ClientForm(
            dialog,
            lambda c: self._on_client_submitted(c, dialog, is_edit=True),
            client=client
        )
        form.pack(fill=tk.BOTH, expand=True)
    
    def _on_client_submitted(self, client, dialog, is_edit=False):
        """Callback quand un client est soumis"""
        try:
            if is_edit:
                # Édition
                self.db.update_client(client)
                messagebox.showinfo("Succès", f"Client {client.nom_complet()} modifié ✓")
                logger.info(f"✓ Client modifié: {client.nom_complet()}")
            else:
                # Création
                self.db.add_client(client)
                messagebox.showinfo("Succès", f"Client {client.nom_complet()} ajouté ✓")
                logger.info(f"✓ Client ajouté: {client.nom_complet()}")
            
            # Fermer la fenêtre et rafraîchir
            dialog.destroy()
            self.refresh_table()
            self.update_statistics()
            # Rafraîchir toute l'application (dashboard, analyses, graphiques...)
            if getattr(self, "controller", None):
                try:
                    self.controller.refresh_all()
                except Exception:
                    logger.exception("Erreur lors du rafraîchissement global")
        
        except Exception as e:
            logger.error(f"❌ Erreur sauvegarde client: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def delete_client(self, client_id: int):
        """Supprime un client"""
        try:
            self.db.delete_client(client_id)
            messagebox.showinfo("Succès", "Client supprimé ✓")
            logger.info(f"✓ Client supprimé: ID {client_id}")
            self.refresh_table()
            self.update_statistics()
            # Rafraîchir toute l'application
            if getattr(self, "controller", None):
                try:
                    self.controller.refresh_all()
                except Exception:
                    logger.exception("Erreur lors du rafraîchissement global")
        
        except Exception as e:
            logger.error(f"❌ Erreur suppression client: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def refresh_table(self):
        """Rafraîchit le tableau"""
        clients = self.db.get_all_clients()
        self.table.refresh(clients)
        self.search_var.set("")
        logger.info("✓ Tableau actualisé")
    
    def _on_search(self, *args):
        """Filtrage par recherche"""
        search_text = self.search_var.get().lower()
        
        all_clients = self.db.get_all_clients()
        filtered = [
            c for c in all_clients
            if search_text in c.nom.lower() 
            or search_text in c.prenom.lower()
        ]
        
        self.table.refresh(filtered)
    
    def update_statistics(self):
        """Met à jour les statistiques"""
        clients = self.db.get_all_clients()
        stat_text = f"Total clients: {len(clients)}"
        self.stat_label.config(text=stat_text)
