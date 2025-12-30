"""DashboardView - Page d'accueil avec KPIs (version moderne et sophistiquée)"""

import tkinter as tk
import ttkbootstrap as ttk
from datetime import datetime

from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.kpi_widget import KPICard, RiskGauge, BadgeWidget
from src.app.gui.widgets.modern_components import (
    ModernSection, FilterBar, StatsGrid, ModernCard, ActionBar, InfoBox
)
from src.app.gui import theme
from src.services.analytics.analyzer import Analyzer
from src.services.scoring.scoring_model import ScoringModel
from src.services.anomaly.anomaly_detector import AnomalyDetector
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class DashboardView(BaseView):
    """Page d'accueil - Dashboard principal avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets du dashboard avec design moderne et SCROLL"""
        
        # Container avec scrollbar pour tout le contenu
        canvas_container = tk.Frame(self, bg=theme.BACKGROUND)
        canvas_container.pack(fill=tk.BOTH, expand=True)
        
        # Canvas pour le scroll
        canvas = tk.Canvas(canvas_container, bg=theme.BACKGROUND, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_container, orient=tk.VERTICAL, command=canvas.yview, bootstyle="primary-round")
        scrollable_frame = tk.Frame(canvas, bg=theme.BACKGROUND)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind mousewheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Section principale dans le frame scrollable
        main_section = ModernSection(
            scrollable_frame,
            title="Dashboard SIGASC",
            icon="📊",
            description="Vue d'ensemble de vos données clients, scores et risques"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        content = main_section.get_content_frame()
        
        # Header avec heure
        header_frame = tk.Frame(content, bg=theme.BACKGROUND)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.time_label = tk.Label(
            header_frame,
            text="",
            font=("Segoe UI", 11),
            bg=theme.BACKGROUND,
            fg=theme.TEXT_MUTED
        )
        self.time_label.pack(side=tk.RIGHT)
        self.update_time()
        
        # Barre de filtres moderne
        self.filter_bar = FilterBar(content)
        self.filter_bar.pack(fill=tk.X, pady=(0, 20))
        
        self.region_combo = self.filter_bar.add_filter(
            "Région",
            ["Toutes", "Île-de-France", "Bretagne", "Occitanie"],
            default="Toutes",
            callback=self.refresh_dashboard
        )
        
        self.age_combo = self.filter_bar.add_filter(
            "Tranche d'âge",
            ["Tous", "18-30", "30-50", "50+"],
            default="Tous",
            callback=self.refresh_dashboard
        )
        
        # Grille de KPIs moderne
        kpi_grid = StatsGrid(content, columns=2)
        kpi_grid.pack(fill=tk.X, pady=(0, 20))
        
        # KPI Cards
        self.kpi_clients = KPICard(
            kpi_grid,
            "👥 Clients",
            "0",
            "Clients en base",
            color=theme.KPI_CLIENTS
        )
        kpi_grid.add_stat_card(self.kpi_clients, row=0, col=0)
        
        self.kpi_scores = KPICard(
            kpi_grid,
            "🎯 Scores",
            "0",
            "Clients scorés",
            color=theme.KPI_SCORES
        )
        kpi_grid.add_stat_card(self.kpi_scores, row=0, col=1)
        
        self.kpi_transactions = KPICard(
            kpi_grid,
            "💳 Transactions",
            "0",
            "Transactions totales",
            color=theme.KPI_TRANSACTIONS
        )
        kpi_grid.add_stat_card(self.kpi_transactions, row=1, col=0)
        
        self.kpi_anomalies = KPICard(
            kpi_grid,
            "⚠️ Anomalies",
            "0",
            "Anomalies détectées",
            color=theme.KPI_ANOMALIES
        )
        kpi_grid.add_stat_card(self.kpi_anomalies, row=1, col=1)
        
        # Section Risques avec carte moderne
        risk_card = ModernCard(content, title="Synthèse des Risques", padding=20)
        risk_card.pack(fill=tk.X, pady=(0, 20))
        risk_content = risk_card.get_content_frame()
        
        self.risk_gauge = RiskGauge(risk_content, risk_level="BAS")
        self.risk_gauge.pack(fill=tk.X, pady=(0, 15))
        
        # Distribution des risques
        dist_frame = tk.Frame(risk_content, bg=theme.SURFACE)
        dist_frame.pack(fill=tk.X)
        
        dist_frame.columnconfigure(0, weight=1)
        dist_frame.columnconfigure(1, weight=1)
        dist_frame.columnconfigure(2, weight=1)
        
        self.badge_bas = BadgeWidget(dist_frame, "BAS: 0", "success")
        self.badge_bas.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        
        self.badge_moyen = BadgeWidget(dist_frame, "MOYEN: 0", "warning")
        self.badge_moyen.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        
        self.badge_eleve = BadgeWidget(dist_frame, "ÉLEVÉ: 0", "danger")
        self.badge_eleve.grid(row=0, column=2, padx=8, pady=8, sticky="ew")
        
        # Section Statistiques avec carte moderne
        stats_card = ModernCard(content, title="Statistiques Rapides", padding=20)
        stats_card.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        stats_content = stats_card.get_content_frame()
        
        self.stats_text = tk.Text(
            stats_content,
            height=10,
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
            stats_content,
            orient=tk.VERTICAL,
            command=self.stats_text.yview,
            bootstyle="secondary-round"
        )
        self.stats_text.config(yscroll=scrollbar.set)
        
        self.stats_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Barre d'actions moderne
        action_bar = ActionBar(content)
        action_bar.pack(pady=(10, 0))
        
        action_bar.add_button(
            "Actualiser",
            icon="🔄",
            style="primary",
            size="large",
            command=self.refresh_dashboard
        )
        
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
