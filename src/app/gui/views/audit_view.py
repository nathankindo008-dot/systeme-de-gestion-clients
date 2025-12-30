"""AuditView - Page d'audit et nettoyage (version moderne)"""

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from pathlib import Path
from datetime import datetime
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.kpi_widget import KPICard
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar, FilterBar, StatsGrid
)
from src.app.gui import theme
from src.services.quality.data_cleaner import DataCleaner
from src.services.quality.audit_report import generate_txt_report, generate_html_report
from src.utils.logger import setup_logger
from src import config

logger = setup_logger(__name__)


class AuditView(BaseView):
    """Page d'audit et nettoyage des données avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets de la page d'audit avec design moderne et SCROLL"""
        
        # Frame scrollable
        from src.app.gui.widgets.scrollable_frame import ScrollableFrame
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        scroll_content = scroll_frame.get_content_frame()
        
        # Section principale
        main_section = ModernSection(
            scroll_content,
            title="Audit & Nettoyage",
            icon="🔍",
            description="Détection de doublons, valeurs aberrantes, imputation des NA, normalisation"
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
        
        # Barre d'actions moderne
        action_bar = ActionBar(content)
        action_bar.pack(fill=tk.X, pady=(0, 20))
        
        action_bar.add_button(
            "Lancer Audit",
            icon="▶️",
            style="info",
            size="normal",
            command=self.run_audit
        )
        
        action_bar.add_button(
            "Nettoyer",
            icon="🧹",
            style="warning",
            size="normal",
            command=self.run_cleaning
        )
        
        action_bar.add_button(
            "Générer rapport",
            icon="📋",
            style="success",
            size="normal",
            command=self.generate_report
        )
        
        # Grille de KPIs moderne
        kpi_grid = StatsGrid(content, columns=3)
        kpi_grid.pack(fill=tk.X, pady=(0, 20))

        self.kpi_dup = KPICard(kpi_grid, "🧩 Doublons", "0", "Doublons détectés", color=theme.DANGER)
        kpi_grid.add_stat_card(self.kpi_dup, row=0, col=0)

        self.kpi_out = KPICard(kpi_grid, "⚠️ Outliers", "0", "Valeurs aberrantes", color=theme.WARNING)
        kpi_grid.add_stat_card(self.kpi_out, row=0, col=1)

        self.kpi_na = KPICard(kpi_grid, "❌ Manquants", "0", "NA / Invalides", color=theme.SECONDARY)
        kpi_grid.add_stat_card(self.kpi_na, row=0, col=2)

        # Carte de détails moderne
        details_card = ModernCard(content, title="Détails de l'audit", padding=15)
        details_card.pack(fill=tk.BOTH, expand=True)
        details_content = details_card.get_content_frame()

        cols = ("Type", "Détail")
        self.tree = ttk.Treeview(
            details_content,
            columns=cols,
            show="headings",
            height=12,
            bootstyle="secondary"
        )
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=300 if c=="Détail" else 120)

        scrollbar = ttk.Scrollbar(
            details_content,
            orient=tk.VERTICAL,
            command=self.tree.yview,
            bootstyle="secondary-round"
        )
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Initialiser DataCleaner
        self.cleaner = DataCleaner(self.db) if self.db else None
        self.audit_results = None
    
    def run_audit(self):
        """Lance l'audit complet"""
        try:
            if not self.cleaner:
                messagebox.showerror("Erreur", "Base de données non disponible")
                return
            # run and show
            self.tree.delete(*self.tree.get_children())
            self.kpi_dup.update_value("0")
            self.kpi_out.update_value("0")
            self.kpi_na.update_value("0")

            # show loading
            self.report_text = None
            self.update()

            # Pass filters from UI
            region = getattr(self, 'region_combo', None) and self.region_combo.get()
            age = getattr(self, 'age_combo', None) and self.age_combo.get()
            self.audit_results = self.cleaner.run_full_audit(region=region, age=age)

            # summary
            summary = self.cleaner.get_audit_summary()

            # populate KPIs
            dup_count = len(self.audit_results.get("duplicates", []))
            out_count = len(self.audit_results.get("outliers", []))
            na_count = len(self.audit_results.get("missing_values", []))

            self.kpi_dup.update_value(str(dup_count))
            self.kpi_out.update_value(str(out_count))
            self.kpi_na.update_value(str(na_count))

            # populate tree with sections
            if summary:
                self.tree.insert("", tk.END, values=("Résumé", summary.replace("\n", "  ")))

            for dup in self.audit_results.get("duplicates", []):
                self.tree.insert("", tk.END, values=("Doublon", f"{dup['nom']} {dup['prenom']} (ID {dup['id1']} vs {dup['id2']})"))

            for outlier in self.audit_results.get("outliers", []):
                self.tree.insert("", tk.END, values=("Outlier", f"{outlier.get('nom','')} - {outlier.get('type','')} ({outlier.get('valeur','')})"))

            for missing in self.audit_results.get("missing_values", []):
                self.tree.insert("", tk.END, values=("Manquant", f"{missing.get('nom','')}: {', '.join(missing.get('problemes',[]))}"))

            for error in self.audit_results.get("logical_errors", []):
                self.tree.insert("", tk.END, values=("Erreur logique", f"{error.get('nom','')}: {error.get('probleme','')}"))

            logger.info("✓ Audit terminé")
            messagebox.showinfo(
                "Audit terminé",
                f"Anomalies détectées:\n  • Doublons: {dup_count}\n  • Outliers: {out_count}\n  • NA/Invalides: {na_count}"
            )
        
        except Exception as e:
            logger.error(f"❌ Erreur audit: {e}")
            messagebox.showerror("Erreur", f"Erreur audit: {str(e)}")
            self.report_text.insert(tk.END, f"\n❌ Erreur: {str(e)}")
    
    def run_cleaning(self):
        """Lance le nettoyage"""
        try:
            if not self.audit_results:
                messagebox.showwarning("Avertissement", "Lancez d'abord l'audit")
                return
            
            response = messagebox.askyesno(
                "Confirmation",
                "Êtes-vous sûr? Cette action modifiera les données."
            )
            
            if not response:
                return
            
            self.report_text.insert(tk.END, "\n\n🧹 Nettoyage en cours...\n")
            self.update()
            
            # Supprimer doublons
            nb_deleted = self.cleaner.remove_duplicates_keep_first()
            self.report_text.insert(tk.END, f"  ✓ {nb_deleted} doublons supprimés\n")
            
            # Corriger erreurs logiques
            nb_fixed = self.cleaner.fix_logical_errors()
            self.report_text.insert(tk.END, f"  ✓ {nb_fixed} erreurs logiques corrigées\n")
            
            self.report_text.insert(tk.END, "\n✓ Nettoyage terminé!\n")
            
            logger.info("✓ Nettoyage terminé")
            messagebox.showinfo("Succès", "Nettoyage terminé avec succès!")
        
        except Exception as e:
            logger.error(f"❌ Erreur nettoyage: {e}")
            messagebox.showerror("Erreur", f"Erreur nettoyage: {str(e)}")
    
    def generate_report(self):
        """Génère et exporte le rapport"""
        try:
            if not self.audit_results:
                messagebox.showwarning("Avertissement", "Lancez d'abord l'audit")
                return
            
            # Sauvegarder TXT
            txt_path = config.AUDIT_REPORTS_DIR / f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            generate_txt_report(self.audit_results, txt_path)
            
            # Sauvegarder HTML
            html_path = config.AUDIT_REPORTS_DIR / f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            generate_html_report(self.audit_results, html_path)
            
            self.report_text.insert(tk.END, f"\n\n✓ Rapport généré:\n")
            self.report_text.insert(tk.END, f"  • TXT: {txt_path}\n")
            self.report_text.insert(tk.END, f"  • HTML: {html_path}\n")
            
            logger.info(f"✓ Rapport généré: {txt_path}")
            messagebox.showinfo("Succès", f"Rapports générés!\n\n{txt_path}\n{html_path}")
        
        except Exception as e:
            logger.error(f"❌ Erreur génération rapport: {e}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
