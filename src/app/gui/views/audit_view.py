"""AuditView - Page d'audit et nettoyage (version complète)"""

import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from pathlib import Path
from datetime import datetime
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.kpi_widget import KPICard
from src.services.quality.data_cleaner import DataCleaner
from src.services.quality.audit_report import generate_txt_report, generate_html_report
from src.utils.logger import setup_logger
from src import config

logger = setup_logger(__name__)


class AuditView(BaseView):
    """Page d'audit et nettoyage des données"""
    
    def create_widgets(self):
        """Crée les widgets de la page d'audit"""
        
        # Titre
        title = ttk.Label(
            self,
            text="🔍 Audit & Nettoyage",
            font=("Segoe UI", 18, "bold")
        )
        title.pack(pady=10)
        
        # Description
        desc = ttk.Label(
            self,
            text="Détection de doublons, valeurs aberrantes, imputation des NA, normalisation.",
            wraplength=600
        )
        desc.pack(pady=5)
        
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
        
        # Boutons d'action
        action_frame = ttk.Frame(self)
        action_frame.pack(pady=12)
        
        btn_audit = ttk.Button(
            action_frame,
            text="▶️ Lancer Audit",
            command=self.run_audit,
            width=20,
            bootstyle="info"
        )
        btn_audit.pack(side=tk.LEFT, padx=8)
        
        btn_clean = ttk.Button(
            action_frame,
            text="🧹 Nettoyer",
            command=self.run_cleaning,
            width=20,
            bootstyle="warning"
        )
        btn_clean.pack(side=tk.LEFT, padx=8)
        
        btn_report = ttk.Button(
            action_frame,
            text="📋 Générer rapport",
            command=self.generate_report,
            width=20,
            bootstyle="success"
        )
        btn_report.pack(side=tk.LEFT, padx=8)
        
        # KPI summary
        kpi_row = ttk.Frame(self)
        kpi_row.pack(fill=tk.X, padx=10, pady=(10, 5))

        self.kpi_dup = KPICard(kpi_row, "🧩 Doublons", "0", "Doublons détectés", color="#ff6b6b")
        self.kpi_dup.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        self.kpi_out = KPICard(kpi_row, "⚠️ Outliers", "0", "Valeurs aberrantes", color="#f39c12")
        self.kpi_out.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        self.kpi_na = KPICard(kpi_row, "❌ Manquants", "0", "NA / Invalides", color="#6c757d")
        self.kpi_na.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        # Details table
        details_frame = ttk.Frame(self)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        cols = ("Type", "Détail")
        self.tree = ttk.Treeview(details_frame, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=300 if c=="Détail" else 120)

        scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.tree.yview)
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
