"""AnalysisView - Page d'analyses statistiques (version complète)"""

import tkinter as tk
import ttkbootstrap as ttk
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.kpi_widget import KPICard
from src.services.analytics.analyzer import Analyzer
from src.utils.logger import setup_logger
import tkinter.messagebox as messagebox

logger = setup_logger(__name__)


class AnalysisView(BaseView):
    """Page d'analyses statistiques"""
    
    def create_widgets(self):
        """Crée les widgets de la page d'analyse"""
        # Titre
        title = ttk.Label(
            self,
            text="📊 Analyses Statistiques",
            font=("Segoe UI", 18, "bold"),
            bootstyle="primary"
        )
        title.pack(pady=8)

        # Description
        desc = ttk.Label(
            self,
            text="Moyenne, médiane, variance, répartitions, tableaux croisés.",
            wraplength=700,
            bootstyle="secondary"
        )
        desc.pack(pady=4)
        
        # Options de filtrage
        filter_frame = ttk.Labelframe(self, text="Filtres", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(filter_frame, text="Région:").pack(side=tk.LEFT, padx=5)
        self.region_combo = ttk.Combobox(
            filter_frame,
            values=["Toutes", "Île-de-France", "Bretagne", "Occitanie"],
            state="readonly",
            width=20
        )
        self.region_combo.pack(side=tk.LEFT, padx=5)
        self.region_combo.set("Toutes")
        
        ttk.Label(filter_frame, text="Tranche d'âge:").pack(side=tk.LEFT, padx=5)
        self.age_combo = ttk.Combobox(
            filter_frame,
            values=["Tous", "18-30", "30-50", "50+"],
            state="readonly",
            width=15
        )
        self.age_combo.pack(side=tk.LEFT, padx=5)
        self.age_combo.set("Tous")
        
        btn_analyze = ttk.Button(
            filter_frame,
            text="Analyser",
            command=self.run_analysis,
            width=15,
            bootstyle="success"
        )
        btn_analyze.pack(side=tk.LEFT, padx=10)
        
        # KPI cards
        kpi_row = ttk.Frame(self)
        kpi_row.pack(fill=tk.X, padx=10, pady=(10, 5))

        self.kpi_total_clients = KPICard(kpi_row, "👥 Clients", "0", "Total clients", color="#3498db")
        self.kpi_total_clients.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        self.kpi_age_mean = KPICard(kpi_row, "👤 Âge moyen", "0", "Âge moyen", color="#6f42c1")
        self.kpi_age_mean.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        self.kpi_revenu_mean = KPICard(kpi_row, "💰 Revenu moyen", "0€", "Revenu moyen", color="#51cf66")
        self.kpi_revenu_mean.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        # Détails (table)
        details_frame = ttk.Frame(self)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cols = ("Metric", "Value")
        self.tree = ttk.Treeview(details_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=200)

        scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.tree.yview)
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
