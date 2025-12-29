"""ExportView - Page d'exportation (version complète)"""

import tkinter as tk
from tkinter import messagebox, filedialog
import ttkbootstrap as ttk
from pathlib import Path

from src.app.gui.views.base_view import BaseView
from src.services.export.excel_exporter import ExcelExporter
try:
  from src.services.export.pdf_exporter import PDFExporter
except Exception:
  PDFExporter = None
from src.utils.logger import setup_logger
from src import config

logger = setup_logger(__name__)


class ExportView(BaseView):
  """Page d'exportation des données"""
    
  def create_widgets(self):
    """Crée les widgets de la page"""
        
    # Titre
    title = ttk.Label(
      self,
      text="💾 Exportation des Données",
      font=("Segoe UI", 18, "bold")
    )
    title.pack(pady=10)
        
    desc = ttk.Label(
      self,
      text="Exportez vos données en Excel ou PDF",
      wraplength=600
    )
    desc.pack(pady=5)
        
    # ====== EXCEL ======
    excel_frame = ttk.Labelframe(self, text="Exportation Excel", padding=15)
    excel_frame.pack(fill=tk.X, padx=10, pady=10)
        
    btn_clients = ttk.Button(
      excel_frame,
      text="📊 Clients en Excel",
      command=self.export_clients_excel,
      width=25
    )
    btn_clients.pack(side=tk.LEFT, padx=5)
        
    btn_scores = ttk.Button(
      excel_frame,
      text="🎯 Scores en Excel",
      command=self.export_scores_excel,
      width=25
    )
    btn_scores.pack(side=tk.LEFT, padx=5)
        
    btn_complete = ttk.Button(
      excel_frame,
      text="📋 Rapport Complet Excel",
      command=self.export_complete_excel,
      width=25
    )
    btn_complete.pack(side=tk.LEFT, padx=5)
        
    # ====== PDF ======
    pdf_frame = ttk.Labelframe(self, text="Exportation PDF", padding=15)
    pdf_frame.pack(fill=tk.X, padx=10, pady=10)
        
    btn_pdf = ttk.Button(
      pdf_frame,
      text="📄 Rapport Complet PDF",
      command=self.export_report_pdf,
      width=25
    )
    btn_pdf.pack(side=tk.LEFT, padx=5)
        
    # ====== RÉSULTATS ======
    results_label = ttk.Label(
      self,
      text="Statut de l'exportation",
      font=("Segoe UI", 12, "bold")
    )
    results_label.pack(pady=10)
        
    results_frame = ttk.Frame(self)
    results_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    self.results_text = tk.Text(results_frame, height=15, width=140)
    scrollbar = ttk.Scrollbar(results_frame, orient=tk.VERTICAL, command=self.results_text.yview)
    self.results_text.config(yscroll=scrollbar.set)
        
    self.results_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    # Initialiser
    self.excel_exporter = ExcelExporter(self.db) if self.db else None
    self.pdf_exporter = PDFExporter(self.db) if (self.db and PDFExporter is not None) else None
    
  def export_clients_excel(self):
    """Exporte les clients en Excel"""
    try:
      if not self.excel_exporter:
        messagebox.showerror("Erreur", "Exporteur non disponible")
        return
            
      self.results_text.delete(1.0, tk.END)
      self.results_text.insert(tk.END, "⏳ Exportation des clients en cours...\n")
      self.update()
            
      path = self.excel_exporter.export_clients()
            
      result = f"""✓ EXPORTATION RÉUSSIE

Fichier: {path.name}
Chemin: {path.parent}
Taille: {path.stat().st_size / 1024:.1f} KB

Vous pouvez ouvrir le fichier à partir du dossier d'exports.
"""
            
      self.results_text.delete(1.0, tk.END)
      self.results_text.insert(tk.END, result)
            
      messagebox.showinfo("Succès", f"Fichier exporté:\n{path}")
      logger.info(f"✓ Clients exportés: {path}")
        
    except Exception as e:
      logger.error(f"❌ Erreur export: {e}")
      messagebox.showerror("Erreur", f"Erreur: {str(e)}")
      self.results_text.insert(tk.END, f"\n❌ Erreur: {str(e)}")
    
  def export_scores_excel(self):
    """Exporte les scores en Excel"""
    try:
      if not self.excel_exporter:
        messagebox.showerror("Erreur", "Exporteur non disponible")
        return
            
      self.results_text.delete(1.0, tk.END)
      self.results_text.insert(tk.END, "⏳ Exportation des scores en cours...\n")
      self.update()
            
      path = self.excel_exporter.export_scores()
            
      result = f"""✓ EXPORTATION RÉUSSIE

Fichier: {path.name}
Chemin: {path.parent}
Taille: {path.stat().st_size / 1024:.1f} KB
"""
            
      self.results_text.delete(1.0, tk.END)
      self.results_text.insert(tk.END, result)
            
      messagebox.showinfo("Succès", f"Fichier exporté:\n{path}")
      logger.info(f"✓ Scores exportés: {path}")
        
    except Exception as e:
      logger.error(f"❌ Erreur export: {e}")
      messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
  def export_complete_excel(self):
    """Exporte le rapport complet en Excel"""
    try:
      if not self.excel_exporter:
        messagebox.showerror("Erreur", "Exporteur non disponible")
        return
            
      self.results_text.delete(1.0, tk.END)
      self.results_text.insert(tk.END, "⏳ Génération du rapport Excel complet...\n")
      self.update()
            
      path = self.excel_exporter.export_complete_report()
            
      result = f"""✓ RAPPORT EXPORTÉ

Fichier: {path.name}
Chemin: {path.parent}
Taille: {path.stat().st_size / 1024:.1f} KB

Le rapport contient:
  • Feuille Clients
  • Feuille Scores
  • Feuille Statistiques
  • Feuille Anomalies
"""
            
      self.results_text.delete(1.0, tk.END)
      self.results_text.insert(tk.END, result)
            
      messagebox.showinfo("Succès", f"Rapport exporté:\n{path}")
      logger.info(f"✓ Rapport complet exporté: {path}")
        
    except Exception as e:
      logger.error(f"❌ Erreur export: {e}")
      messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
  def export_report_pdf(self):
    """Exporte le rapport en PDF"""
    try:
      if not self.pdf_exporter:
        messagebox.showerror("Erreur", "Exporteur PDF non disponible")
        return
            
      self.results_text.delete(1.0, tk.END)
      self.results_text.insert(tk.END, "⏳ Génération du rapport PDF...\n")
      self.update()
            
      try:
        path = self.pdf_exporter.export_report()
                
        result = f"""✓ RAPPORT PDF GÉNÉRÉ

Fichier: {path.name}
Chemin: {path.parent}
Taille: {path.stat().st_size / 1024:.1f} KB

Le rapport contient:
  • Statistiques générales
  • Résultats du scoring
  • Anomalies détectées
  • Tableaux de synthèse
"""
                
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, result)
                
        messagebox.showinfo("Succès", f"PDF généré:\n{path}")
        logger.info(f"✓ Rapport PDF généré: {path}")
            
      except ImportError as ie:
        error_msg = f"""❌ ERREUR: reportlab n'est pas installé

Installez-le avec:
  pip install reportlab

Ensuite relancez l'application."""
                
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, error_msg)
        messagebox.showerror("Erreur", error_msg)
        logger.error(f"❌ reportlab manquant: {ie}")
        
    except Exception as e:
      logger.error(f"❌ Erreur export: {e}")
      messagebox.showerror("Erreur", f"Erreur: {str(e)}")
