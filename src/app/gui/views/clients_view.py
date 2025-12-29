"""ClientsView - Page de gestion complète des clients (CRUD)"""

import tkinter as tk
import ttkbootstrap as ttk
from tkinter import messagebox
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.client_form import ClientForm
from src.app.gui.widgets.client_table import ClientTable
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ClientsView(BaseView):
    """Page de gestion des clients"""
    
    def create_widgets(self):
        """Crée les widgets de la page"""
        
        # Titre
        title = ttk.Label(
            self,
            text="👥 Gestion des Clients",
            font=("Segoe UI", 20, "bold"),
            bootstyle="primary"
        )
        title.pack(pady=10)
        
        # Description
        desc = ttk.Label(
            self,
            text="Ajouter, modifier ou supprimer des clients",
            wraplength=600
        )
        desc.pack(pady=5)
        
        # Bouton Ajouter
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)
        
        btn_add = ttk.Button(
            btn_frame,
            text="➕ Ajouter un client",
            command=self.show_add_form,
            width=25,
            bootstyle="success"
        )
        btn_add.pack(side=tk.LEFT, padx=5)
        
        btn_refresh = ttk.Button(
            btn_frame,
            text="🔄 Actualiser",
            command=self.refresh_table,
            width=25,
            bootstyle="info"
        )
        btn_refresh.pack(side=tk.LEFT, padx=5)
        
        # Recherche
        search_frame = ttk.Labelframe(self, text="Recherche", padding=10)
        search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(search_frame, text="Chercher:").pack(side=tk.LEFT, padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._on_search)
        
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=40)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        # Tableau
        table_frame = ttk.Labelframe(self, text="Clients", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.table = ClientTable(
            table_frame,
            self.db.get_all_clients(),
            self.show_edit_form,
            self.delete_client
        )
        self.table.pack(fill=tk.BOTH, expand=True)
        
        # Statistiques
        stat_frame = ttk.Labelframe(self, text="Statistiques", padding=10)
        stat_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.stat_label = ttk.Label(stat_frame, text="", font=("Segoe UI", 10))
        self.stat_label.pack()
        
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
