"""
ClientForm - Formulaire de saisie/édition client
Réutilisable pour ajout et modification
"""

import tkinter as tk
import ttkbootstrap as ttk
from typing import Dict, Optional, Callable
from src.domain.models import Client
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ClientForm(ttk.Frame):
    """
    Formulaire pour ajouter/modifier un client
    
    Responsabilités:
    - Afficher les champs
    - Valider les données
    - Retourner un objet Client
    """
    
    def __init__(self, parent, on_submit: Callable, client: Optional[Client] = None, **kwargs):
        """
        Initialise le formulaire
        
        Args:
            parent: Parent widget
            on_submit: Callback quand on valide (reçoit un Client)
            client: Client à éditer (None pour création)
        """
        super().__init__(parent, **kwargs)
        
        self.on_submit = on_submit
        self.client = client
        self.is_edit = client is not None
        
        # Variables
        self.var_nom = tk.StringVar(value=client.nom if client else "")
        self.var_prenom = tk.StringVar(value=client.prenom if client else "")
        self.var_age = tk.StringVar(value=str(client.age) if client else "")
        # Convertir M/F en Masculin/Féminin pour l'affichage
        sexe_display = client.sexe if client else "M"
        if sexe_display == "M":
            sexe_display = "Masculin"
        elif sexe_display == "F":
            sexe_display = "Féminin"
        self.var_sexe = tk.StringVar(value=sexe_display)
        self.var_revenu = tk.StringVar(value=str(client.revenu) if client else "")
        self.var_region = tk.StringVar(value=client.region if client else "")
        self.var_anciennete = tk.StringVar(value=str(client.anciennete) if client else "")
        self.var_score = tk.StringVar(value=str(client.score_initial) if client else "50")
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crée les champs du formulaire"""
        
        # Titre
        title = "✏️ Modifier le client" if self.is_edit else "➕ Ajouter un nouveau client"
        title_label = ttk.Label(
            self,
            text=title,
            font=("Segoe UI", 14, "bold")
        )
        title_label.pack(pady=10)
        
        # Cadre principal avec scroll
        main_frame = ttk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Grille 2 colonnes
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        row = 0
        
        # NOM
        ttk.Label(main_frame, text="Nom *", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        entry_nom = ttk.Entry(main_frame, textvariable=self.var_nom, width=30)
        entry_nom.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # PRÉNOM
        ttk.Label(main_frame, text="Prénom *", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        entry_prenom = ttk.Entry(main_frame, textvariable=self.var_prenom, width=30)
        entry_prenom.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # ÂGE
        ttk.Label(main_frame, text="Âge *", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        entry_age = ttk.Spinbox(main_frame, from_=18, to=120, textvariable=self.var_age, width=30)
        entry_age.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # SEXE - Seulement Masculin et Féminin
        ttk.Label(main_frame, text="Sexe *", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        combo_sexe = ttk.Combobox(
            main_frame,
            textvariable=self.var_sexe,
            values=["Masculin", "Féminin"],
            state="readonly",
            width=28
        )
        combo_sexe.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # REVENU
        ttk.Label(main_frame, text="Revenu (€) *", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        entry_revenu = ttk.Entry(main_frame, textvariable=self.var_revenu, width=30)
        entry_revenu.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # RÉGION - Permet d'ajouter d'autres villes
        ttk.Label(main_frame, text="Région/Ville *", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        combo_region = ttk.Combobox(
            main_frame,
            textvariable=self.var_region,
            values=[
                "Île-de-France",
                "Bretagne",
                "Occitanie",
                "Auvergne-Rhône-Alpes",
                "Nouvelle-Aquitaine",
                "Bourgogne-Franche-Comté",
                "Hauts-de-France",
                "Normandie",
                "PACA",
                "Corse",
                "Paris",
                "Lyon",
                "Marseille",
                "Toulouse",
                "Nice",
                "Nantes",
                "Strasbourg",
                "Montpellier",
                "Bordeaux",
                "Lille",
            ],
            state="normal",  # Permet de saisir une ville personnalisée
            width=28
        )
        combo_region.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # ANCIENNETÉ
        ttk.Label(main_frame, text="Ancienneté (ans) *", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        entry_anciennete = ttk.Spinbox(main_frame, from_=0, to=50, textvariable=self.var_anciennete, width=30)
        entry_anciennete.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # SCORE INITIAL
        ttk.Label(main_frame, text="Score Initial (0-100)", font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=5)
        entry_score = ttk.Spinbox(main_frame, from_=0, to=100, textvariable=self.var_score, width=30)
        entry_score.grid(row=row, column=1, sticky="ew", padx=5, pady=5)
        row += 1
        
        # Boutons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        btn_save = ttk.Button(
            btn_frame,
            text="✓ Enregistrer",
            command=self.validate_and_submit,
            width=15,
            bootstyle="primary"
        )
        btn_save.pack(side=tk.LEFT, padx=5)
        
        btn_cancel = ttk.Button(
            btn_frame,
            text="✕ Annuler",
            command=self._on_cancel,
            width=15,
            bootstyle="secondary-outline"
        )
        btn_cancel.pack(side=tk.LEFT, padx=5)
    
    def validate_and_submit(self):
        """Valide et envoie le formulaire"""
        try:
            # Valider
            errors = self._validate()
            
            if errors:
                error_msg = "Erreurs de validation:\n\n" + "\n".join([f"• {e}" for e in errors])
                import tkinter.messagebox as messagebox
                messagebox.showerror("Erreur de validation", error_msg)
                return
            
            # Convertir Masculin/Féminin en M/F pour la base de données
            sexe_value = self.var_sexe.get()
            if sexe_value == "Masculin":
                sexe_value = "M"
            elif sexe_value == "Féminin":
                sexe_value = "F"
            
            # Créer l'objet Client
            client = Client(
                nom=self.var_nom.get().strip(),
                prenom=self.var_prenom.get().strip(),
                age=int(self.var_age.get()),
                sexe=sexe_value,
                revenu=float(self.var_revenu.get()),
                region=self.var_region.get(),
                anciennete=int(self.var_anciennete.get()),
                score_initial=float(self.var_score.get()),
            )
            
            # Si édition, garder l'ID
            if self.is_edit:
                client.id_client = self.client.id_client
            
            # Callback
            self.on_submit(client)
            
            logger.info(f"✓ Client validé: {client.nom_complet()}")
        
        except Exception as e:
            logger.error(f"❌ Erreur validation: {e}")
            import tkinter.messagebox as messagebox
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def _validate(self) -> list:
        """Valide les données"""
        errors = []
        
        # Nom
        if not self.var_nom.get().strip():
            errors.append("Nom requis")
        
        # Prénom
        if not self.var_prenom.get().strip():
            errors.append("Prénom requis")
        
        # Âge
        try:
            age = int(self.var_age.get())
            if age < 18 or age > 120:
                errors.append("Âge entre 18 et 120")
        except ValueError:
            errors.append("Âge invalide")
        
        # Revenu
        try:
            revenu = float(self.var_revenu.get())
            if revenu < 0:
                errors.append("Revenu doit être positif")
        except ValueError:
            errors.append("Revenu invalide")
        
        # Région
        if not self.var_region.get().strip():
            errors.append("Région requise")
        
        # Ancienneté
        try:
            anciennete = int(self.var_anciennete.get())
            if anciennete < 0 or anciennete > 50:
                errors.append("Ancienneté entre 0 et 50")
        except ValueError:
            errors.append("Ancienneté invalide")
        
        return errors
    
    def _on_cancel(self):
        """Ferme le formulaire"""
        self.destroy()
