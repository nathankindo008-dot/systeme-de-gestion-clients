"""DashboardView - Page d'accueil avec KPIs (version complète)"""

import tkinter as tk
import ttkbootstrap as ttk
from datetime import datetime

from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.kpi_widget import KPICard, RiskGauge, BadgeWidget
from src.services.analytics.analyzer import Analyzer
from src.services.scoring.scoring_model import ScoringModel
from src.services.anomaly.anomaly_detector import AnomalyDetector
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class DashboardView(BaseView):
    """Page d'accueil - Dashboard principal"""
    
    def create_widgets(self):
        """Crée les widgets du dashboard"""
        
        # ====== HEADER ======
        header_frame = ttk.Frame(self)
        header_frame.pack(fill=tk.X, padx=10, pady=10)
        
        title = ttk.Label(
            header_frame,
            text="📊 Dashboard SIGASC",
            font=("Segoe UI", 20, "bold")
        )
        title.pack(side=tk.LEFT)
        
        self.time_label = ttk.Label(
            header_frame,
            text="",
            font=("Segoe UI", 10)
        )
        self.time_label.pack(side=tk.RIGHT)
        
        # Mettre à jour l'heure
        self.update_time()
        
        # ====== FILTRES RAPIDES ======
        filter_frame = ttk.Frame(self)
        filter_frame.pack(fill=tk.X, padx=10, pady=4)

        ttk.Label(filter_frame, text="Région:").pack(side=tk.LEFT, padx=6)
        self.region_combo = ttk.Combobox(
            filter_frame,
            values=["Toutes", "Île-de-France", "Bretagne", "Occitanie"],
            state="readonly",
            width=18
        )
        self.region_combo.pack(side=tk.LEFT, padx=4)
        self.region_combo.set("Toutes")

        ttk.Label(filter_frame, text="Tranche d'âge:").pack(side=tk.LEFT, padx=6)
        self.age_combo = ttk.Combobox(
            filter_frame,
            values=["Tous", "18-30", "30-50", "50+"],
            state="readonly",
            width=12
        )
        self.age_combo.pack(side=tk.LEFT, padx=4)
        self.age_combo.set("Tous")
        
        # Séparateur
        sep = ttk.Separator(self, orient=tk.HORIZONTAL)
        sep.pack(fill=tk.X, padx=10, pady=5)
        
        # ====== KPIs PRINCIPAUX ======
        kpi_frame = ttk.Labelframe(self, text="Indicateurs Clés", padding=10)
        kpi_frame.pack(fill=tk.BOTH, padx=10, pady=10)
        
        # Grille 2x2
        kpi_frame.columnconfigure(0, weight=1)
        kpi_frame.columnconfigure(1, weight=1)
        
        # KPI 1: Nombre de clients
        self.kpi_clients = KPICard(
            kpi_frame,
            "👥 Clients",
            "0",
            "Clients en base",
            color="#3498db"
        )
        self.kpi_clients.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        # KPI 2: Nombre de scores
        self.kpi_scores = KPICard(
            kpi_frame,
            "🎯 Scores",
            "0",
            "Clients scorés",
            color="#51cf66"
        )
        self.kpi_scores.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        # KPI 3: Nombre de transactions
        self.kpi_transactions = KPICard(
            kpi_frame,
            "💳 Transactions",
            "0",
            "Transactions totales",
            color="#f39c12"
        )
        self.kpi_transactions.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        # KPI 4: Anomalies
        self.kpi_anomalies = KPICard(
            kpi_frame,
            "⚠️ Anomalies",
            "0",
            "Anomalies détectées",
            color="#ff6b6b"
        )
        self.kpi_anomalies.grid(row=1, column=1, sticky="nsew", padx=5, pady=5)
        
        # ====== RISQUE GLOBAL ======
        risk_frame = ttk.Labelframe(self, text="Synthèse des Risques", padding=10)
        risk_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.risk_gauge = RiskGauge(risk_frame, risk_level="BAS")
        self.risk_gauge.pack(fill=tk.X)
        
        # Distribution des risques en sous-widgets
        dist_frame = ttk.Frame(risk_frame)
        dist_frame.pack(fill=tk.X, padx=10, pady=10)
        
        dist_frame.columnconfigure(0, weight=1)
        dist_frame.columnconfigure(1, weight=1)
        dist_frame.columnconfigure(2, weight=1)
        
        self.badge_bas = BadgeWidget(dist_frame, "BAS: 0", "success")
        self.badge_bas.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        self.badge_moyen = BadgeWidget(dist_frame, "MOYEN: 0", "warning")
        self.badge_moyen.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        self.badge_eleve = BadgeWidget(dist_frame, "ÉLEVÉ: 0", "danger")
        self.badge_eleve.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        # ====== STATISTIQUES ======
        stats_frame = ttk.Labelframe(self, text="Statistiques Rapides", padding=10)
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.stats_text = tk.Text(stats_frame, height=8, width=140, bg="#f8f9fa")
        scrollbar = ttk.Scrollbar(stats_frame, orient=tk.VERTICAL, command=self.stats_text.yview)
        self.stats_text.config(yscroll=scrollbar.set)
        
        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bouton refresh
        refresh_frame = ttk.Frame(self)
        refresh_frame.pack(pady=10)
        
        btn_refresh = ttk.Button(
            refresh_frame,
            text="🔄 Actualiser",
            command=self.refresh_dashboard,
            width=25
        )
        btn_refresh.pack()
        
        # Initialiser
        self.analyzer = Analyzer(self.db) if self.db else None
        self.scoring_model = ScoringModel(self.db) if self.db else None
        self.anomaly_detector = AnomalyDetector(self.db) if self.db else None
        
        # Charger les données initiales
        self.refresh_dashboard()
    
    def update_time(self):
        """Met à jour l'heure"""
        now = datetime.now().strftime("%H:%M:%S")
        self.time_label.config(text=now)
        self.after(1000, self.update_time)
    
    def refresh_dashboard(self):
        """Actualise tous les KPIs"""
        try:
            logger.info("🔄 Actualisation du dashboard...")
            
            if not self.db or not self.analyzer:
                logger.warning("Database ou Analyzer non disponible")
                return
            # Lire filtres
            region = getattr(self, 'region_combo', None) and self.region_combo.get()
            age = getattr(self, 'age_combo', None) and self.age_combo.get()

            # CLIENTS (filtré)
            stats = self.analyzer.get_basic_stats(region=region, age=age)
            nb_clients = stats.get('nb_clients', len(self.db.get_all_clients()))
            self.kpi_clients.update_value(str(nb_clients))
            
            # SCORES (filtrés par clients)
            clients_all = self.db.get_all_clients()
            # apply same filters to obtain client ids
            clients_filtered = clients_all
            if region and region not in ("Toutes", "Tous", None):
                clients_filtered = [c for c in clients_filtered if getattr(c, 'region', None) == region]
            if age and age not in ("Tous", "Toutes", None):
                age_str = str(age)
                if "+" in age_str:
                    try:
                        lower = int(age_str.replace('+', '').split()[0])
                        clients_filtered = [c for c in clients_filtered if getattr(c, 'age', 0) >= lower]
                    except Exception:
                        pass
                elif '-' in age_str:
                    try:
                        parts = age_str.split('-')
                        low = int(parts[0])
                        high = int(parts[1])
                        clients_filtered = [c for c in clients_filtered if low <= getattr(c, 'age', 0) <= high]
                    except Exception:
                        pass

            client_ids = {c.id_client for c in clients_filtered}
            scores = self.db.get_all_scores()
            filtered_scores = [s for s in scores if getattr(s, 'id_client', None) in client_ids]
            nb_scores = len(filtered_scores)
            self.kpi_scores.update_value(str(nb_scores))
            
            # TRANSACTIONS (sur clients filtrés)
            total_transactions = 0
            for client in clients_filtered:
                trans = self.db.get_transactions_by_client(client.id_client)
                total_transactions += len(trans)
            self.kpi_transactions.update_value(str(total_transactions))
            
            # ANOMALIES
            anom_report = self.anomaly_detector.detect_all_anomalies()
            nb_anomalies = anom_report.get('nb_total', 0)
            self.kpi_anomalies.update_value(str(nb_anomalies))
            
            # RISQUES
            if scores:
                nb_bas = sum(1 for s in scores if s.niveau_risque == "BAS")
                nb_moyen = sum(1 for s in scores if s.niveau_risque == "MOYEN")
                nb_eleve = sum(1 for s in scores if s.niveau_risque == "ÉLEVÉ")
                
                # Déterminer le risque global (pire cas)
                if nb_eleve > 0:
                    risk_level = "ÉLEVÉ"
                elif nb_moyen > 0:
                    risk_level = "MOYEN"
                else:
                    risk_level = "BAS"
                
                # Mettre à jour les badges
                self.badge_bas.destroy()
                self.badge_bas = BadgeWidget(
                    self.badge_bas.master,
                    f"BAS: {nb_bas}",
                    "success"
                )
                self.badge_bas.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
                
                self.badge_moyen.destroy()
                self.badge_moyen = BadgeWidget(
                    self.badge_moyen.master,
                    f"MOYEN: {nb_moyen}",
                    "warning"
                )
                self.badge_moyen.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
                
                self.badge_eleve.destroy()
                self.badge_eleve = BadgeWidget(
                    self.badge_eleve.master,
                    f"ÉLEVÉ: {nb_eleve}",
                    "danger"
                )
                self.badge_eleve.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
            
            # STATISTIQUES
            stats = self.analyzer.get_basic_stats()
            
            stats_text = f"""
╔════════════════════════════════════════════════════════════════════════════╗
║                    STATISTIQUES RÉCAPITULATIVES                           ║
╚════════════════════════════════════════════════════════════════════════════╝

📊 DONNÉES GÉNÉRALES
  • Clients: {nb_clients}
  • Transactions: {total_transactions}
  • Scores: {nb_scores}
  • Anomalies: {nb_anomalies}

👤 ÂGE
  • Moyenne: {stats.get('age', {}).get('moyenne', 0):.1f} ans
  • Médiane: {stats.get('age', {}).get('mediane', 0):.1f} ans
  • Écart-type: {stats.get('age', {}).get('ecart_type', 0):.1f}

💰 REVENU
  • Moyenne: {stats.get('revenu', {}).get('moyenne', 0):,.0f}€
  • Médiane: {stats.get('revenu', {}).get('mediane', 0):,.0f}€
  • Total: {stats.get('revenu', {}).get('total', 0):,.0f}€

Dernière actualisation: {datetime.now().strftime('%H:%M:%S')}
"""
            
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats_text)
            self.stats_text.config(state=tk.DISABLED)
            
            logger.info("✓ Dashboard actualisé")
        
        except Exception as e:
            logger.error(f"❌ Erreur refresh dashboard: {e}")
            self.stats_text.config(state=tk.NORMAL)
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, f"❌ Erreur: {str(e)}")
            self.stats_text.config(state=tk.DISABLED)
