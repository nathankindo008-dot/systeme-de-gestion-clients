"""
ClientTable - Tableau des clients avec tri et sélection
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import List, Callable, Optional
from src.domain.models import Client
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ClientTable(ttk.Frame):
    """
    Tableau interactif des clients
    Avec tri, sélection, actions
    """
    
    def __init__(self, parent, clients: List[Client], on_edit: Callable, on_delete: Callable, **kwargs):
        """
        Initialise le tableau
        
        Args:
            parent: Parent widget
            clients: Liste des clients
            on_edit: Callback édition
            on_delete: Callback suppression
        """
        super().__init__(parent, **kwargs)
        
        self.clients = clients
        self.on_edit = on_edit
        self.on_delete = on_delete
        self.selected_client = None
        
        self._create_widgets()
        self._load_data()
    
    def _create_widgets(self):
        """Crée le tableau"""
        
        # Frame avec scrollbar
        frame = ttk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview
        columns = ("ID", "Nom", "Prénom", "Âge", "Sexe", "Revenu", "Région", "Ancienneté")
        
        self.tree = ttk.Treeview(
            frame,
            columns=columns,
            height=15,
            show="headings"
        )
        
        # Configurer les colonnes
        column_widths = {
            "ID": 40,
            "Nom": 100,
            "Prénom": 100,
            "Âge": 50,
            "Sexe": 50,
            "Revenu": 100,
            "Région": 150,
            "Ancienneté": 80,
        }
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=column_widths.get(col, 100))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.config(yscroll=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind sélection
        self.tree.bind("<<TreeviewSelect>>", self._on_select)
        # Double-clic pour éditer
        self.tree.bind("<Double-1>", self._on_double_click)
        # Touche Delete pour supprimer
        self.tree.bind_all("<Delete>", self._on_delete_key)
        
        # Boutons d'action
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=5, pady=10)
        
        btn_edit = ttk.Button(
            btn_frame,
            text="✏️ Modifier",
            command=self._on_edit,
            width=20,
            bootstyle="warning"
        )
        btn_edit.pack(side=tk.LEFT, padx=5)
        
        btn_delete = ttk.Button(
            btn_frame,
            text="🗑️ Supprimer",
            command=self._on_delete_click,
            width=20,
            bootstyle="danger"
        )
        btn_delete.pack(side=tk.LEFT, padx=5)

        # Menu contextuel (clic droit)
        self.context_menu = tk.Menu(self, tearoff=0)
        self.context_menu.add_command(label="✏️ Modifier", command=self._on_edit)
        self.context_menu.add_command(label="🗑️ Supprimer", command=self._on_delete_click)
        self.tree.bind("<Button-3>", self._on_right_click)
    
    def _load_data(self):
        """Charge les clients dans le tableau"""
        self.tree.delete(*self.tree.get_children())
        
        # Fonction helper pour convertir M/F en Masculin/Féminin
        def format_sexe(sexe):
            if sexe == "M":
                return "Masculin"
            elif sexe == "F":
                return "Féminin"
            return sexe
        
        for client in self.clients:
            self.tree.insert("", tk.END, values=(
                client.id_client,
                client.nom,
                client.prenom,
                client.age,
                format_sexe(client.sexe),
                f"{client.revenu:,.0f}€",
                client.region,
                client.anciennete,
            ))
    
    def _on_select(self, event):
        """Quand on sélectionne une ligne"""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            values = self.tree.item(item)["values"]
            client_id = values[0]
            
            # Trouver le client
            for client in self.clients:
                if client.id_client == client_id:
                    self.selected_client = client
                    break
    
    def _on_edit(self):
        """Édite le client sélectionné"""
        if not self.selected_client:
            import tkinter.messagebox as messagebox
            messagebox.showwarning("Avertissement", "Sélectionnez un client")
            return
        
        self.on_edit(self.selected_client)

    def _on_double_click(self, event):
        """Double-clic sur une ligne -> ouvrir l'éditeur"""
        # identifier l'item sous le curseur
        item = self.tree.identify_row(event.y)
        if not item:
            return
        values = self.tree.item(item)["values"]
        client_id = values[0]
        for client in self.clients:
            if client.id_client == client_id:
                self.selected_client = client
                break
        self._on_edit()

    def _on_delete_key(self, event):
        """Suppression via touche Delete"""
        # Empêcher la propagation globale si rien sélectionné
        if not self.selected_client:
            return
        self._on_delete_click()

    def _on_right_click(self, event):
        """Affiche le menu contextuel"""
        # sélectionner l'item sous le curseur
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            values = self.tree.item(item)["values"]
            client_id = values[0]
            for client in self.clients:
                if client.id_client == client_id:
                    self.selected_client = client
                    break
            try:
                self.context_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.context_menu.grab_release()
    
    def _on_delete_click(self):
        """Supprime le client sélectionné"""
        if not self.selected_client:
            import tkinter.messagebox as messagebox
            messagebox.showwarning("Avertissement", "Sélectionnez un client")
            return
        
        # Confirmation
        import tkinter.messagebox as messagebox
        if messagebox.askyesno(
            "Confirmation",
            f"Êtes-vous sûr de vouloir supprimer {self.selected_client.nom_complet()} ?"
        ):
            self.on_delete(self.selected_client.id_client)
    
    def refresh(self, clients: List[Client]):
        """Rafraîchit le tableau"""
        self.clients = clients
        self._load_data()
        self.selected_client = None
