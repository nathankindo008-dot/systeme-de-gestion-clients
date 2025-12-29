"""ScoringView - Page de scoring et classification (version complète)"""

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.services.scoring.scoring_model import ScoringModel
from src.services.scoring.explain import ScoreExplainer
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ScoringView(BaseView):
    """Page de scoring et classification des risques"""
    
    def create_widgets(self):
        """Crée les widgets de la page de scoring"""
        
        # Titre
        title = ttk.Label(
            self,
            text="🎯 Scoring & Risques",
            font=("Segoe UI", 18, "bold")
        )
        title.pack(pady=10)
        
        # Description
        desc = ttk.Label(
            self,
            text="Calcul du score final et classification des niveaux de risque",
            wraplength=600
        )
        desc.pack(pady=5)
        
        # Boutons d'action
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=20)
        
        btn_calculate = ttk.Button(
            action_frame,
            text="⚙️ Scorer tous les clients",
            command=self.calculate_all_scores,
            width=25
        )
        btn_calculate.pack(side=tk.LEFT, padx=10)
        
        btn_analyze = ttk.Button(
            action_frame,
            text="🔍 Analyser un client",
            command=self.analyze_client,
            width=25
        )
        btn_analyze.pack(side=tk.LEFT, padx=10)
        
        btn_report = ttk.Button(
            action_frame,
            text="📋 Rapport de scoring",
            command=self.show_report,
            width=25
        )
        btn_report.pack(side=tk.LEFT, padx=10)
        
        # Résultats
        results_label = ttk.Label(
            self, 
            text="Résultats du scoring", 
            font=("Segoe UI", 12, "bold")
        )
        results_label.pack(pady=10)
        
        # Frame avec scrollbar
        results_frame = ttk.Frame(self)
        results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.results_text = tk.Text(results_frame, height=20, width=140)
        scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_text.yview)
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
        """Analyse un client spécifique"""
        try:
            if not self.scoring_model or not self.explainer:
                messagebox.showerror("Erreur", "Services non disponibles")
                return
            
            clients = self.db.get_all_clients()
            
            if not clients:
                messagebox.showwarning("Avertissement", "Aucun client en base")
                return
            
            # Créer une fenêtre de sélection simple
            client_names = [f"{c.nom_complet()} (ID: {c.id_client})" for c in clients]
            
            # Pour simplifier, on va juste analyser le 1er client
            client_id = clients[0].id_client
            
            self.results_text.delete(1.0, tk.END)
            self.results_text.insert(tk.END, "⏳ Analyse du client en cours...\n\n")
            self.update()
            
            # Calculer le score si nécessaire
            result = self.scoring_model.score_client(client_id)
            
            if result:
                result_text = f"""
CLIENT: {result['nom']}

SCORE: {result['score']:.1f}/100
NIVEAU DE RISQUE: {result['risque']}

DÉTAILS DU SCORE:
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
