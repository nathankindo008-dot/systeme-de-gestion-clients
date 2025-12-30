"""AnalysisView - Page d'analyses statistiques (version moderne)"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.kpi_widget import KPICard
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar, FilterBar, StatsGrid
)
from src.app.gui import theme
from src.services.analytics.analyzer import Analyzer
from src.utils.logger import setup_logger
import tkinter.messagebox as messagebox

logger = setup_logger(__name__)


class AnalysisView(BaseView):
    """Page d'analyses statistiques avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets de la page d'analyse avec design moderne et SCROLL"""
        
        # Frame scrollable
        from src.app.gui.widgets.scrollable_frame import ScrollableFrame
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        scroll_content = scroll_frame.get_content_frame()
        
        # Section principale
        main_section = ModernSection(
            scroll_content,
            title="Analyses Statistiques",
            icon="📊",
            description="Moyenne, médiane, variance, répartitions, tableaux croisés"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        content = main_section.get_content_frame()
        
        # Barre de filtres moderne
        self.filter_bar = FilterBar(content)
        self.filter_bar.pack(fill=tk.X, pady=(0, 20))
        
        self.region_combo = self.filter_bar.add_filter(
            "Région",
            ["Toutes", "Île-de-France", "Bretagne", "Occitanie"],
            default="Toutes"
        )
        
        self.age_combo = self.filter_bar.add_filter(
            "Tranche d'âge",
            ["Tous", "18-30", "30-50", "50+"],
            default="Tous"
        )
        
        # Bouton d'analyse
        action_bar = ActionBar(content)
        action_bar.pack(fill=tk.X, pady=(0, 20))
        
        action_bar.add_button(
            "Analyser",
            icon="🔍",
            style="success",
            size="large",
            command=self.run_analysis
        )
        
        action_bar.add_button(
            "Analyser un client",
            icon="👤",
            style="primary",
            size="normal",
            command=self.analyze_specific_client
        )
        
        # Grille de KPIs moderne
        kpi_grid = StatsGrid(content, columns=3)
        kpi_grid.pack(fill=tk.X, pady=(0, 20))

        self.kpi_total_clients = KPICard(kpi_grid, "👥 Clients", "0", "Total clients", color=theme.INFO)
        kpi_grid.add_stat_card(self.kpi_total_clients, row=0, col=0)

        self.kpi_age_mean = KPICard(kpi_grid, "👤 Âge moyen", "0", "Âge moyen", color="#6f42c1")
        kpi_grid.add_stat_card(self.kpi_age_mean, row=0, col=1)

        self.kpi_revenu_mean = KPICard(kpi_grid, "💰 Revenu moyen", "0€", "Revenu moyen", color=theme.SUCCESS)
        kpi_grid.add_stat_card(self.kpi_revenu_mean, row=0, col=2)

        # Carte de détails moderne
        details_card = ModernCard(content, title="Détails des statistiques", padding=15)
        details_card.pack(fill=tk.BOTH, expand=True)
        details_content = details_card.get_content_frame()

        cols = ("Metric", "Value")
        self.tree = ttk.Treeview(
            details_content,
            columns=cols,
            show="headings",
            height=12,
            bootstyle="secondary"
        )
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=200)

        scrollbar = ttk.Scrollbar(
            details_content,
            orient=tk.VERTICAL,
            command=self.tree.yview,
            bootstyle="secondary-round"
        )
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Initialiser Analyzer
        self.analyzer = Analyzer(self.db) if self.db else None
    
    def run_analysis(self):
        """Lance l'analyse"""
        try:
            if not self.analyzer:
                messagebox.showerror("Erreur", "Base de données non disponible")
                return
            
            region = self.region_combo.get()
            age = self.age_combo.get()
            
            # clear tree
            for it in self.tree.get_children():
                self.tree.delete(it)
            
            # Afficher le rapport récapitulatif (simple ligne in tree)
            report = self.analyzer.get_summary_report(region=region, age=age)
            # clear tree
            for it in self.tree.get_children():
                self.tree.delete(it)
            self.tree.insert("", tk.END, values=("Résumé", report.replace("\n", "  ")))

            # Afficher les statistiques de base (avec filtres)
            stats = self.analyzer.get_basic_stats(region=region, age=age)

            if stats:
                # update KPI cards (use filtered counts from stats when available)
                filtered_count = stats.get('nb_clients', None)
                if filtered_count is None:
                    filtered_count = len(self.db.get_all_clients())
                self.kpi_total_clients.update_value(str(filtered_count))

                if "age" in stats:
                    self.kpi_age_mean.update_value(f"{stats['age']['moyenne']:.1f}")
                    self.tree.insert("", tk.END, values=("Âge - Moyenne", f"{stats['age']['moyenne']:.1f}"))
                    self.tree.insert("", tk.END, values=("Âge - Médiane", f"{stats['age']['mediane']:.1f}"))
                    self.tree.insert("", tk.END, values=("Âge - Écart-type", f"{stats['age']['ecart_type']:.1f}"))

                if "revenu" in stats:
                    self.kpi_revenu_mean.update_value(f"{stats['revenu']['moyenne']:,.0f}€")
                    self.tree.insert("", tk.END, values=("Revenu - Moyenne", f"{stats['revenu']['moyenne']:,.0f}€"))
                    self.tree.insert("", tk.END, values=("Revenu - Médiane", f"{stats['revenu']['mediane']:,.0f}€"))
                    self.tree.insert("", tk.END, values=("Revenu - Total", f"{stats['revenu']['total']:,.0f}€"))

                if "anciennete" in stats:
                    self.tree.insert("", tk.END, values=("Ancienneté - Moyenne", f"{stats['anciennete']['moyenne']:.1f} ans"))
            
            logger.info(f"✓ Analyse complétée (région={region}, âge={age})")
        
        except Exception as e:
            logger.error(f"❌ Erreur analyse: {e}")
            messagebox.showerror("Erreur", f"Erreur analyse: {str(e)}")
            try:
                self.tree.insert("", tk.END, values=("Erreur", str(e)))
            except Exception:
                pass
    
    def analyze_specific_client(self):
        """Analyse un client spécifique sélectionné"""
        try:
            if not self.analyzer or not self.db:
                messagebox.showerror("Erreur", "Base de données non disponible")
                return
            
            clients = self.db.get_all_clients()
            
            if not clients:
                messagebox.showwarning("Avertissement", "Aucun client en base")
                return
            
            # Créer une fenêtre de sélection de client
            from tkinter import simpledialog
            
            # Créer une fenêtre de dialogue personnalisée pour sélectionner un client
            dialog = tk.Toplevel(self)
            dialog.title("Sélectionner un client à analyser")
            dialog.geometry("500x400")
            dialog.transient(self)
            dialog.grab_set()
            
            # Frame pour la liste
            list_frame = ttk.Frame(dialog, padding=10)
            list_frame.pack(fill=tk.BOTH, expand=True)
            
            # Label
            ttk.Label(
                list_frame,
                text="Sélectionnez un client:",
                font=("Segoe UI", 11, "bold")
            ).pack(anchor=tk.W, pady=(0, 10))
            
            # Liste des clients
            client_listbox = tk.Listbox(list_frame, height=15, font=("Segoe UI", 10))
            client_listbox.pack(fill=tk.BOTH, expand=True)
            
            # Remplir la liste
            client_dict = {}
            for client in clients:
                display_text = f"ID: {client.id_client} - {client.nom_complet()} - {client.region} - {client.age} ans"
                client_listbox.insert(tk.END, display_text)
                client_dict[display_text] = client
            
            # Scrollbar
            scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=client_listbox.yview)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            client_listbox.configure(yscrollcommand=scrollbar.set)
            
            selected_client = [None]  # Utiliser une liste pour pouvoir modifier dans la fonction
            
            def on_select():
                selection = client_listbox.curselection()
                if selection:
                    index = selection[0]
                    display_text = client_listbox.get(index)
                    selected_client[0] = client_dict[display_text]
                    dialog.destroy()
            
            def on_double_click(event):
                on_select()
            
            client_listbox.bind("<Double-Button-1>", on_double_click)
            
            # Boutons
            btn_frame = ttk.Frame(dialog, padding=10)
            btn_frame.pack(fill=tk.X)
            
            ttk.Button(
                btn_frame,
                text="Analyser",
                command=on_select,
                bootstyle="success"
            ).pack(side=tk.RIGHT, padx=5)
            
            ttk.Button(
                btn_frame,
                text="Annuler",
                command=dialog.destroy,
                bootstyle="secondary"
            ).pack(side=tk.RIGHT, padx=5)
            
            # Attendre la sélection
            dialog.wait_window()
            
            if selected_client[0]:
                client = selected_client[0]
                self._display_client_analysis(client)
        
        except Exception as e:
            logger.error(f"❌ Erreur analyse client: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def _display_client_analysis(self, client):
        """Affiche l'analyse d'un client spécifique"""
        try:
            # Vider l'arbre
            for it in self.tree.get_children():
                self.tree.delete(it)
            
            # Afficher les informations du client
            self.tree.insert("", tk.END, values=("=== CLIENT ===", ""))
            self.tree.insert("", tk.END, values=("ID", str(client.id_client)))
            self.tree.insert("", tk.END, values=("Nom complet", client.nom_complet()))
            self.tree.insert("", tk.END, values=("Âge", f"{client.age} ans"))
            # Convertir M/F en Masculin/Féminin pour l'affichage
            sexe_display = client.sexe
            if sexe_display == "M":
                sexe_display = "Masculin"
            elif sexe_display == "F":
                sexe_display = "Féminin"
            self.tree.insert("", tk.END, values=("Sexe", sexe_display))
            self.tree.insert("", tk.END, values=("Revenu", f"{client.revenu:,.0f}€"))
            self.tree.insert("", tk.END, values=("Région", client.region))
            self.tree.insert("", tk.END, values=("Ancienneté", f"{client.anciennete} ans"))
            self.tree.insert("", tk.END, values=("Score initial", f"{client.score_initial:.1f}"))
            
            # Analyser ce client spécifique
            stats = self.analyzer.get_basic_stats(clients=[client])
            
            if stats:
                self.tree.insert("", tk.END, values=("=== STATISTIQUES ===", ""))
                
                if "age" in stats:
                    self.tree.insert("", tk.END, values=("Âge", f"{stats['age']['moyenne']:.1f} ans"))
                
                if "revenu" in stats:
                    self.tree.insert("", tk.END, values=("Revenu", f"{stats['revenu']['moyenne']:,.0f}€"))
                
                if "anciennete" in stats:
                    self.tree.insert("", tk.END, values=("Ancienneté", f"{stats['anciennete']['moyenne']:.1f} ans"))
            
            # Mettre à jour les KPIs avec les données du client
            self.kpi_total_clients.update_value("1")
            if stats and "age" in stats:
                self.kpi_age_mean.update_value(f"{stats['age']['moyenne']:.1f}")
            if stats and "revenu" in stats:
                self.kpi_revenu_mean.update_value(f"{stats['revenu']['moyenne']:,.0f}€")
            
            logger.info(f"✓ Analyse client {client.id_client} complétée")
            messagebox.showinfo("Succès", f"Analyse du client {client.nom_complet()} terminée")
        
        except Exception as e:
            logger.error(f"❌ Erreur affichage analyse client: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
