"""ScoringView - Page de scoring et classification (version moderne)"""

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar
)
from src.app.gui import theme
from src.services.scoring.scoring_model import ScoringModel
from src.services.scoring.explain import ScoreExplainer
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ScoringView(BaseView):
    """Page de scoring et classification des risques avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets de la page de scoring avec design moderne et SCROLL"""
        
        # Frame scrollable
        from src.app.gui.widgets.scrollable_frame import ScrollableFrame
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        scroll_content = scroll_frame.get_content_frame()
        
        # Section principale
        main_section = ModernSection(
            scroll_content,
            title="Scoring & Risques",
            icon="🎯",
            description="Calcul du score final et classification des niveaux de risque"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        content = main_section.get_content_frame()
        
        # Barre d'actions moderne
        action_bar = ActionBar(content)
        action_bar.pack(fill=tk.X, pady=(0, 20))
        
        action_bar.add_button(
            "Scorer tous les clients",
            icon="⚙️",
            style="primary",
            size="normal",
            command=self.calculate_all_scores
        )
        
        action_bar.add_button(
            "Analyser un client",
            icon="🔍",
            style="info",
            size="normal",
            command=self.analyze_client
        )
        
        action_bar.add_button(
            "Rapport de scoring",
            icon="📋",
            style="success",
            size="normal",
            command=self.show_report
        )
        
        # Carte de résultats moderne
        results_card = ModernCard(content, title="Résultats du scoring", padding=15)
        results_card.pack(fill=tk.BOTH, expand=True)
        results_content = results_card.get_content_frame()
        
        self.results_text = tk.Text(
            results_content,
            height=20,
            width=140,
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN,
            font=("Consolas", 10),
            relief=tk.FLAT,
            borderwidth=0,
            padx=10,
            pady=10
        )
        scrollbar = ttk.Scrollbar(
            results_content,
            orient=tk.VERTICAL,
            command=self.results_text.yview,
            bootstyle="secondary-round"
        )
        self.results_text.config(yscroll=scrollbar.set)
        
        self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Initialiser
        self.scoring_model = ScoringModel(self.db) if self.db else None
        self.explainer = ScoreExplainer(self.db) if self.db else None
    
    def calculate_all_scores(self):
        """Calcule tous les scores"""
        try:
            if not self.scoring_model:
                messagebox.showerror("Erreur", "ScoringModel non disponible")
                return
            
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, "⏳ Calcul des scores en cours...\n\n")
            self.update()
            
            # Lancer le scoring
            report = self.scoring_model.score_all_clients()
            
            # Afficher les résultats
            result_text = f"""
✓ SCORING COMPLET TERMINÉ

Timestamp: {report['timestamp']}
Clients traités: {report['nb_scored']} / {report['nb_clients']}

DISTRIBUTION DES RISQUES:
  • BAS (risque faible):        {report['nb_bas']:3d} clients
  • MOYEN (risque modéré):      {report['nb_moyen']:3d} clients
  • ÉLEVÉ (risque élevé):       {report['nb_eleve']:3d} clients

POURCENTAGES:
  • BAS:   {report['nb_bas']/max(1, report['nb_clients'])*100:5.1f}%
  • MOYEN: {report['nb_moyen']/max(1, report['nb_clients'])*100:5.1f}%
  • ÉLEVÉ: {report['nb_eleve']/max(1, report['nb_clients'])*100:5.1f}%
"""
            
            if report['errors']:
                result_text += f"\n⚠️ Erreurs ({len(report['errors'])}):\n"
                for error in report['errors'][:5]:
                    result_text += f"  • {error}\n"
            
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, result_text)
            
            # Afficher aussi le rapport de scoring
            scoring_report = self.scoring_model.get_scoring_report()
            self.results_text.insert(tk.END, "\n" + scoring_report)
            
            logger.info("✓ Scoring complet terminé")
            messagebox.showinfo("Succès", f"Scoring terminé!\n\n{report['nb_scored']} clients traités")
        
        except Exception as e:
            logger.error(f"❌ Erreur scoring: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
            self.results_text.insert(tk.END, f"\n❌ Erreur: {str(e)}")
    
    def analyze_client(self):
        """Analyse un client spécifique sélectionné"""
        try:
            if not self.scoring_model or not self.explainer:
                messagebox.showerror("Erreur", "Services non disponibles")
                return
            
            clients = self.db.get_all_clients()
            
            if not clients:
                messagebox.showwarning("Avertissement", "Aucun client en base")
                return
            
            # Créer une fenêtre de sélection de client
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
                display_text = f"ID: {client.id_client} - {client.nom_complet()} - {client.region} - Score: {client.score_initial:.1f}"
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
                client_id = client.id_client
                
                self.results_text.delete(1.0, tk.END)
                self.results_text.insert(tk.END, "⏳ Analyse du client en cours...\n\n")
                self.update()
                
                # Calculer le score si nécessaire
                result = self.scoring_model.score_client(client_id)
                
                if result:
                    result_text = f"""
═══════════════════════════════════════════════════════════════
  ANALYSE DU CLIENT: {result['nom']}
═══════════════════════════════════════════════════════════════

📊 SCORE GLOBAL: {result['score']:.1f}/100
🎯 NIVEAU DE RISQUE: {result['risque']}

📋 DÉTAILS DU SCORE:
"""
                    
                    for key, value in result['details'].items():
                        result_text += f"  • {key}: {value:.1f}\n"
                    
                    result_text += "\n" + "="*60 + "\n"
                    
                    # Explication détaillée
                    explanation = self.explainer.explain_score(client_id)
                    result_text += explanation
                    
                    self.results_text.delete(1.0, tk.END)
                    self.results_text.insert(tk.END, result_text)
                    
                    logger.info(f"✓ Analyse client {client_id} complétée")
                    messagebox.showinfo("Succès", f"Analyse du client {client.nom_complet()} terminée")
                else:
                    messagebox.showerror("Erreur", "Impossible d'analyser le client")
        
        except Exception as e:
            logger.error(f"❌ Erreur analyse client: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def show_report(self):
        """Affiche le rapport de scoring"""
        try:
            if not self.scoring_model:
                messagebox.showerror("Erreur", "ScoringModel non disponible")
                return
            
            report = self.scoring_model.get_scoring_report()
            
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, report)
            
            logger.info("✓ Rapport de scoring affiché")
        
        except Exception as e:
            logger.error(f"❌ Erreur rapport: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
