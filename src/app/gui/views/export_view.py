"""ExportView - Page d'exportation (version moderne)"""

import tkinter as tk
from tkinter import messagebox, filedialog
import ttkbootstrap as ttk
from pathlib import Path

from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar
)
from src.app.gui import theme
from src.services.export.excel_exporter import ExcelExporter
try:
  from src.services.export.pdf_exporter import PDFExporter
except Exception:
  PDFExporter = None
from src.utils.logger import setup_logger
from src import config

logger = setup_logger(__name__)


class ExportView(BaseView):
  """Page d'exportation des données avec design moderne"""
    
  def create_widgets(self):
    """Crée les widgets de la page avec design moderne et SCROLL"""
        
    # Frame scrollable
    from src.app.gui.widgets.scrollable_frame import ScrollableFrame
    scroll_frame = ScrollableFrame(self)
    scroll_frame.pack(fill=tk.BOTH, expand=True)
    scroll_content = scroll_frame.get_content_frame()
        
    # Section principale
    main_section = ModernSection(
      scroll_content,
      title="Exportation des Données",
      icon="💾",
      description="Exportez vos données en Excel ou PDF"
    )
    main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
    
    content = main_section.get_content_frame()
        
    # Carte Excel moderne
    excel_card = ModernCard(content, title="Exportation Excel", padding=20)
    excel_card.pack(fill=tk.X, pady=(0, 20))
    excel_content = excel_card.get_content_frame()
    
    excel_action_bar = ActionBar(excel_content)
    excel_action_bar.pack(fill=tk.X)
    
    excel_action_bar.add_button(
      "Clients en Excel",
      icon="📊",
      style="primary",
      size="normal",
      command=self.export_clients_excel
    )
    
    excel_action_bar.add_button(
      "Scores en Excel",
      icon="🎯",
      style="success",
      size="normal",
      command=self.export_scores_excel
    )
    
    excel_action_bar.add_button(
      "Rapport Complet Excel",
      icon="📋",
      style="info",
      size="normal",
      command=self.export_complete_excel
    )
        
    # Carte PDF moderne
    pdf_card = ModernCard(content, title="Exportation PDF", padding=20)
    pdf_card.pack(fill=tk.X, pady=(0, 20))
    pdf_content = pdf_card.get_content_frame()
    
    pdf_action_bar = ActionBar(pdf_content)
    pdf_action_bar.pack(fill=tk.X)
    
    pdf_action_bar.add_button(
      "Rapport Complet PDF",
      icon="📄",
      style="danger",
      size="large",
      command=self.export_report_pdf
    )
        
    # Carte de résultats moderne
    results_card = ModernCard(content, title="Statut de l'exportation", padding=15)
    results_card.pack(fill=tk.BOTH, expand=True)
    results_content = results_card.get_content_frame()
        
    self.results_text = tk.Text(
      results_content,
      height=15,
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
