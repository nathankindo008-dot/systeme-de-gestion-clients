"""ImportView - Page d'importation CSV/XLSX (version moderne)"""

import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from pathlib import Path
import pandas as pd
from src.app.gui.views.base_view import BaseView
from src.app.gui.widgets.modern_components import (
    ModernSection, ModernCard, ActionBar, InfoBox
)
from src.app.gui import theme
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ImportView(BaseView):
    """Page d'importation de données CSV/XLSX avec design moderne"""
    
    def create_widgets(self):
        """Crée les widgets de la page d'import avec design moderne et SCROLL"""
        
        # Frame scrollable
        from src.app.gui.widgets.scrollable_frame import ScrollableFrame
        scroll_frame = ScrollableFrame(self)
        scroll_frame.pack(fill=tk.BOTH, expand=True)
        scroll_content = scroll_frame.get_content_frame()
        
        # Section principale
        main_section = ModernSection(
            scroll_content,
            title="Importation de Données",
            icon="📥",
            description="Importez vos données clients depuis un fichier CSV ou Excel"
        )
        main_section.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        content = main_section.get_content_frame()
        
        # InfoBox
        info = InfoBox(
            content,
            "Formats supportés: CSV (.csv), Excel (.xlsx, .xls). Les colonnes doivent inclure: nom, prenom, age, sexe, revenu, region, anciennete, score_initial.",
            type="info"
        )
        info.pack(fill=tk.X, pady=(0, 20))
        
        # Barre d'actions moderne
        action_bar = ActionBar(content)
        action_bar.pack(fill=tk.X, pady=(0, 20))
        
        action_bar.add_button(
            "Importer CSV",
            icon="📄",
            style="primary",
            size="large",
            command=self.import_csv
        )
        
        action_bar.add_button(
            "Importer Excel",
            icon="📊",
            style="success",
            size="large",
            command=self.import_excel
        )
        
        # Carte de prévisualisation moderne
        preview_card = ModernCard(content, title="Aperçu des données", padding=15)
        preview_card.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        preview_content = preview_card.get_content_frame()
        
        self.preview_text = tk.Text(
            preview_content,
            height=15,
            width=140,
            bg=theme.SURFACE,
            fg=theme.TEXT_MAIN,
            font=("Consolas", 9),
            relief=tk.FLAT,
            borderwidth=0,
            padx=10,
            pady=10
        )
        scrollbar = ttk.Scrollbar(
            preview_content,
            orient=tk.VERTICAL,
            command=self.preview_text.yview,
            bootstyle="secondary-round"
        )
        self.preview_text.config(yscroll=scrollbar.set)
        
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Carte de statut moderne
        status_card = ModernCard(content, padding=15)
        status_card.pack(fill=tk.X)
        status_content = status_card.get_content_frame()
        
        self.status_label = tk.Label(
            status_content,
            text="✓ En attente d'importation...",
            font=("Segoe UI", 11),
            bg=theme.SURFACE,
            fg=theme.SUCCESS
        )
        self.status_label.pack(anchor=tk.W)
    
    def import_csv(self):
        """Importe un fichier CSV"""
        try:
            file_path = filedialog.askopenfilename(
                title="Sélectionner un fichier CSV",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
            )
            
            if not file_path:
                return
            
            logger.info(f"🔄 Importation CSV: {file_path}")
            self.status_label.config(text="⏳ Import en cours...")
            self.preview_text.delete(1.0, tk.END)
            
            # Lire le CSV
            df = pd.read_csv(file_path, encoding="utf-8")
            logger.info(f"✓ CSV lu: {len(df)} lignes")
            
            # Normaliser les colonnes
            df.columns = df.columns.str.lower().str.strip()
            
            # Insérer les clients en base
            imported_count = 0
            errors = []
            
            for idx, row in df.iterrows():
                try:
                    from src.domain.models import Client
                    from datetime import datetime
                    
                    client = Client(
                        nom=str(row.get("nom", "")).strip(),
                        prenom=str(row.get("prenom", "")).strip(),
                        age=int(row.get("age", 0)) if pd.notna(row.get("age")) else 0,
                        sexe=str(row.get("sexe", "M")).strip(),
                        revenu=float(row.get("revenu", 0)) if pd.notna(row.get("revenu")) else 0.0,
                        region=str(row.get("region", "Île-de-France")).strip(),
                        anciennete=int(row.get("anciennete", 0)) if pd.notna(row.get("anciennete")) else 0,
                        score_initial=float(row.get("score_initial", 0)) if pd.notna(row.get("score_initial")) else 0.0,
                        date_creation=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    )
                    
                    self.db.add_client(client)
                    imported_count += 1
                    
                except Exception as e:
                    logger.warning(f"Erreur import ligne {idx}: {e}")
                    errors.append(f"Ligne {idx + 1}: {str(e)}")
            
            # Afficher la prévisualisation
            preview_text = df.head(10).to_string()
            self.preview_text.insert(tk.END, f"Aperçu des {min(10, len(df))} premières lignes:\n\n{preview_text}")
            
            # Mettre à jour le statut
            self.status_label.config(
                text=f"✓ Import réussi: {imported_count} clients importés"
            )
            
            # Message de succès
            messagebox.showinfo(
                "✓ Succès",
                f"Import du fichier réussi!\n\n"
                f"Clients importés: {imported_count}\n"
                f"Lignes totales: {len(df)}"
            )
            
            logger.info(f"✓ Import CSV terminé: {imported_count} clients")
            
        except UnicodeDecodeError:
            # Essayer latin-1
            try:
                df = pd.read_csv(file_path, encoding="latin-1")
                self.import_from_dataframe(df)
                logger.info("✓ CSV importé (encoding: latin-1)")
            except Exception as e:
                logger.error(f"❌ Erreur import CSV: {e}")
                messagebox.showerror("❌ Erreur", f"Erreur d'importation: {str(e)}")
                self.status_label.config(text=f"❌ Erreur: {str(e)}")
        
        except Exception as e:
            logger.error(f"❌ Erreur import CSV: {e}")
            messagebox.showerror("❌ Erreur", f"Erreur d'importation: {str(e)}")
            self.status_label.config(text=f"❌ Erreur: {str(e)}")
    
    def import_excel(self):
        """Importe un fichier Excel"""
        try:
            file_path = filedialog.askopenfilename(
                title="Sélectionner un fichier Excel",
                filetypes=[("Excel files", "*.xlsx"), ("XLS files", "*.xls"), ("All files", "*.*")]
            )
            
            if not file_path:
                return
            
            logger.info(f"🔄 Importation Excel: {file_path}")
            self.status_label.config(text="⏳ Import en cours...")
            self.preview_text.delete(1.0, tk.END)
            
            # Lire l'Excel
            df = pd.read_excel(file_path, sheet_name=0)
            logger.info(f"✓ Excel lu: {len(df)} lignes")
            
            # Normaliser les colonnes
            df.columns = df.columns.str.lower().str.strip()
            
            # Insérer les clients en base
            imported_count = 0
            
            for idx, row in df.iterrows():
                try:
                    from src.domain.models import Client
                    from datetime import datetime
                    
                    client = Client(
                        nom=str(row.get("nom", "")).strip(),
                        prenom=str(row.get("prenom", "")).strip(),
                        age=int(row.get("age", 0)) if pd.notna(row.get("age")) else 0,
                        sexe=str(row.get("sexe", "M")).strip(),
                        revenu=float(row.get("revenu", 0)) if pd.notna(row.get("revenu")) else 0.0,
                        region=str(row.get("region", "Île-de-France")).strip(),
                        anciennete=int(row.get("anciennete", 0)) if pd.notna(row.get("anciennete")) else 0,
                        score_initial=float(row.get("score_initial", 0)) if pd.notna(row.get("score_initial")) else 0.0,
                        date_creation=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    )
                    
                    self.db.add_client(client)
                    imported_count += 1
                    
                except Exception as e:
                    logger.warning(f"Erreur import ligne {idx}: {e}")
            
            # Afficher la prévisualisation
            preview_text = df.head(10).to_string()
            self.preview_text.insert(tk.END, f"Aperçu des {min(10, len(df))} premières lignes:\n\n{preview_text}")
            
            # Mettre à jour le statut
            self.status_label.config(
                text=f"✓ Import réussi: {imported_count} clients importés"
            )
            
            # Message de succès
            messagebox.showinfo(
                "✓ Succès",
                f"Import du fichier réussi!\n\n"
                f"Clients importés: {imported_count}\n"
                f"Lignes totales: {len(df)}"
            )
            
            logger.info(f"✓ Import Excel terminé: {imported_count} clients")
            
        except Exception as e:
            logger.error(f"❌ Erreur import Excel: {e}")
            messagebox.showerror("❌ Erreur", f"Erreur d'importation: {str(e)}")
            self.status_label.config(text=f"❌ Erreur: {str(e)}")
    
    def import_from_dataframe(self, df: pd.DataFrame):
        """Insère les données d'un DataFrame en base"""
        from src.domain.models import Client
        from datetime import datetime
        
        imported_count = 0
        df.columns = df.columns.str.lower().str.strip()
        
        for idx, row in df.iterrows():
            try:
                client = Client(
                    nom=str(row.get("nom", "")).strip(),
                    prenom=str(row.get("prenom", "")).strip(),
                    age=int(row.get("age", 0)) if pd.notna(row.get("age")) else 0,
                    sexe=str(row.get("sexe", "M")).strip(),
                    revenu=float(row.get("revenu", 0)) if pd.notna(row.get("revenu")) else 0.0,
                    region=str(row.get("region", "Île-de-France")).strip(),
                    anciennete=int(row.get("anciennete", 0)) if pd.notna(row.get("anciennete")) else 0,
                    score_initial=float(row.get("score_initial", 0)) if pd.notna(row.get("score_initial")) else 0.0,
                    date_creation=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
                self.db.add_client(client)
                imported_count += 1
            except Exception as e:
                logger.warning(f"Erreur ligne {idx}: {e}")
        
        self.status_label.config(text=f"✓ Import réussi: {imported_count} clients")
