"""ImportView - Page d'importation CSV/XLSX (version simple mais fonctionnelle)"""

import tkinter as tk
from tkinter import filedialog, messagebox
import ttkbootstrap as ttk
from pathlib import Path
import pandas as pd
from src.app.gui.views.base_view import BaseView
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ImportView(BaseView):
    """Page d'importation de données CSV/XLSX"""
    
    def create_widgets(self):
        """Crée les widgets de la page d'import"""
        
        # Titre
        title = ttk.Label(
            self,
            text="📥 Importation de Données",
            font=("Segoe UI", 18, "bold")
        )
        title.pack(pady=10)
        
        # Description
        desc = ttk.Label(
            self,
            text="Sélectionnez un fichier CSV ou XLSX à importer.",
            wraplength=600
        )
        desc.pack(pady=5)
        
        # Zone de boutons
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=20)
        
        btn_csv = ttk.Button(
            button_frame,
            text="📄 Importer CSV",
            command=self.import_csv,
            width=20
        )
        btn_csv.pack(side=tk.LEFT, padx=10)
        
        btn_excel = ttk.Button(
            button_frame,
            text="📊 Importer Excel",
            command=self.import_excel,
            width=20
        )
        btn_excel.pack(side=tk.LEFT, padx=10)
        
        # Zone de prévisualisation
        preview_label = ttk.Label(
            self, 
            text="Aperçu des données", 
            font=("Segoe UI", 12, "bold")
        )
        preview_label.pack(pady=10)
        
        # Frame avec scrollbar pour la preview
        preview_frame = ttk.Frame(self)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.preview_text = tk.Text(preview_frame, height=12, width=140)
        scrollbar = ttk.Scrollbar(preview_frame, orient=tk.VERTICAL, command=self.preview_text.yview)
        self.preview_text.config(yscroll=scrollbar.set)
        
        self.preview_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Statut
        status_frame = ttk.Frame(self)
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_label = ttk.Label(
            status_frame, 
            text="✓ En attente d'importation...",
            font=("Segoe UI", 10)
        )
        self.status_label.pack(side=tk.LEFT)
    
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
