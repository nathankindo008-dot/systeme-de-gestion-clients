"""
DataImporter - Importation et intégration des données
Lecture CSV/XLSX, validation, détection doublons, insertion
"""

import pandas as pd
from pathlib import Path
from typing import Tuple, List, Dict, Any, Optional
from datetime import datetime

from src.utils.logger import setup_logger
from src.utils.exceptions import ImportException
from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client, Transaction

logger = setup_logger(__name__)


class DataImporter:
    """
    Importateur de données pour SIGASC
    
    Responsabilités:
    - Lire fichiers CSV/XLSX
    - Mapper colonnes
    - Prévisualiser données
    - Détecter doublons
    - Valider avant insertion
    - Insérer en base de données
    """
    
    # Colonnes attendues pour les clients
    EXPECTED_CLIENT_COLUMNS = {
        "nom": "nom",
        "prenom": "prenom",
        "age": "age",
        "sexe": "sexe",
        "revenu": "revenu",
        "region": "region",
        "anciennete": "anciennete",
        "score_initial": "score_initial",
    }
    
    # Colonnes attendues pour les transactions
    EXPECTED_TRANSACTION_COLUMNS = {
        "id_client": "id_client",
        "montant": "montant",
        "type_op": "type_op",
        "date_op": "date_op",
    }
    
    def __init__(self, db: DatabaseManager):
        """
        Initialise le DataImporter
        
        Args:
            db: DatabaseManager
        """
        self.db = db
        self.last_import_data = None
        self.last_import_metadata = {
            "filename": None,
            "nb_rows": 0,
            "nb_imported": 0,
            "nb_duplicates": 0,
            "nb_errors": 0,
            "timestamp": None,
        }
        
        logger.info("✓ DataImporter initialisé")
    
    # ============================================================================
    # LECTURE DES FICHIERS
    # ============================================================================
    
    def read_csv(self, file_path: Path) -> pd.DataFrame:
        """
        Lit un fichier CSV
        
        Args:
            file_path: Chemin vers le fichier CSV
        
        Returns:
            DataFrame pandas
        
        Raises:
            ImportException
        """
        try:
            df = pd.read_csv(file_path, encoding="utf-8")
            logger.info(f"✓ CSV lu: {file_path} ({len(df)} lignes)")
            return df
        except UnicodeDecodeError:
            # Essayer autre encodage
            try:
                df = pd.read_csv(file_path, encoding="latin-1")
                logger.info(f"✓ CSV lu (latin-1): {file_path} ({len(df)} lignes)")
                return df
            except Exception as e:
                raise ImportException(f"Erreur lecture CSV {file_path}: {e}")
        except Exception as e:
            raise ImportException(f"Erreur lecture CSV {file_path}: {e}")
    
    def read_excel(self, file_path: Path, sheet_name: int = 0) -> pd.DataFrame:
        """
        Lit un fichier Excel
        
        Args:
            file_path: Chemin vers le fichier XLSX
            sheet_name: Index de la feuille (par défaut 0)
        
        Returns:
            DataFrame pandas
        
        Raises:
            ImportException
        """
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            logger.info(f"✓ Excel lu: {file_path} ({len(df)} lignes)")
            return df
        except Exception as e:
            raise ImportException(f"Erreur lecture Excel {file_path}: {e}")
    
    # ============================================================================
    # NETTOYAGE ET VALIDATION
    # ============================================================================
    
    def normalize_columns(self, df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
        """
        Normalise les noms de colonnes (renomme selon mapping)
        
        Args:
            df: DataFrame
            column_mapping: Dict {nom_original: nom_cible}
        
        Returns:
            DataFrame avec colonnes renommées
        
        Raises:
            ImportException
        """
        try:
            # Convertir en minuscules
            df.columns = df.columns.str.lower().str.strip()
            
            # Vérifier les colonnes manquantes
            missing = [col for col in column_mapping.keys() if col not in df.columns]
            if missing:
                logger.warning(f"Colonnes manquantes: {missing}")
            
            # Renommer selon le mapping
            rename_map = {k: v for k, v in column_mapping.items() if k in df.columns}
            df = df.rename(columns=rename_map)
            
            logger.info(f"✓ Colonnes normalisées: {list(df.columns)}")
            return df
        except Exception as e:
            raise ImportException(f"Erreur normalisation colonnes: {e}")
    
    def clean_dataframe(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Nettoie le DataFrame (types, dates, valeurs manquantes)
        
        Args:
            df: DataFrame
        
        Returns:
            (DataFrame nettoyé, rapport de nettoyage)
        
        Raises:
            ImportException
        """
        try:
            report = {
                "rows_before": len(df),
                "rows_after": 0,
                "na_detected": df.isna().sum().to_dict(),
                "na_dropped": 0,
                "na_filled": 0,
                "type_errors": [],
            }
            
            # Supprimer les lignes complètement vides
            df = df.dropna(how="all")
            report["na_dropped"] = report["rows_before"] - len(df)
            
            # Corriger les types
            if "age" in df.columns:
                df["age"] = pd.to_numeric(df["age"], errors="coerce").fillna(0).astype(int)
            
            if "revenu" in df.columns:
                df["revenu"] = pd.to_numeric(df["revenu"], errors="coerce").fillna(0.0)
            
            if "anciennete" in df.columns:
                df["anciennete"] = pd.to_numeric(df["anciennete"], errors="coerce").fillna(0).astype(int)
            
            # Imputer les NA restantes
            for col in df.columns:
                if df[col].isna().sum() > 0:
                    if df[col].dtype in ["float64", "int64"]:
                        df[col] = df[col].fillna(df[col].median())
                    else:
                        df[col] = df[col].fillna("INCONNU")
                    report["na_filled"] += 1
            
            report["rows_after"] = len(df)
            
            logger.info(f"✓ Nettoyage: {report}")
            return df, report
        except Exception as e:
            raise ImportException(f"Erreur nettoyage données: {e}")
    
    # ============================================================================
    # DÉTECTION DE DOUBLONS
    # ============================================================================
    
    def detect_duplicates(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
        """
        Détecte les doublons dans le DataFrame
        Compare avec la base de données
        
        Args:
            df: DataFrame
        
        Returns:
            (DataFrame sans doublons, liste des doublons détectés)
        
        Raises:
            ImportException
        """
        try:
            duplicates_found = []
            
            # Doublons internes (dans le fichier)
            internal_duplicates = df[df.duplicated(subset=["nom", "prenom"], keep=False)]
            if len(internal_duplicates) > 0:
                logger.warning(f"⚠️ {len(internal_duplicates)} doublons internes détectés")
                duplicates_found.extend(internal_duplicates.to_dict("records"))
            
            # Doublons externes (vs base de données)
            existing_clients = self.db.get_all_clients()
            external_duplicates = []
            external_indices = []  # Indices des lignes à supprimer
            
            for idx, row in df.iterrows():
                for existing in existing_clients:
                    if (row.get("nom", "").lower() == existing.nom.lower() and
                        row.get("prenom", "").lower() == existing.prenom.lower()):
                        external_duplicates.append({
                            "type": "externe",
                            "nom": row.get("nom"),
                            "prenom": row.get("prenom"),
                            "existing_id": existing.id_client,
                        })
                        external_indices.append(idx)
                        break  # Un seul doublon externe par ligne
            
            if len(external_duplicates) > 0:
                logger.warning(f"⚠️ {len(external_duplicates)} doublons externes détectés")
                duplicates_found.extend(external_duplicates)
            
            # Supprimer les doublons internes et externes du DataFrame
            df_clean = df.drop_duplicates(subset=["nom", "prenom"], keep="first")
            # Supprimer aussi les doublons externes
            if external_indices:
                df_clean = df_clean.drop(index=external_indices, errors='ignore')
            
            return df_clean, duplicates_found
        except Exception as e:
            raise ImportException(f"Erreur détection doublons: {e}")
    
    # ============================================================================
    # CONVERSION EN OBJETS MÉTIER
    # ============================================================================
    
    def df_to_clients(self, df: pd.DataFrame) -> List[Client]:
        """
        Convertit un DataFrame en liste d'objets Client
        
        Args:
            df: DataFrame avec colonnes clients
        
        Returns:
            Liste de Client
        
        Raises:
            ImportException
        """
        try:
            clients = []
            for _, row in df.iterrows():
                client = Client(
                    nom=str(row.get("nom", "")).strip(),
                    prenom=str(row.get("prenom", "")).strip(),
                    age=int(row.get("age", 0)),
                    sexe=str(row.get("sexe", "M")).strip(),
                    revenu=float(row.get("revenu", 0.0)),
                    region=str(row.get("region", "Île-de-France")).strip(),
                    anciennete=int(row.get("anciennete", 0)),
                    score_initial=float(row.get("score_initial", 0.0)),
                    date_creation=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
                clients.append(client)
            
            logger.info(f"✓ {len(clients)} clients convertis")
            return clients
        except Exception as e:
            raise ImportException(f"Erreur conversion clients: {e}")
    
    # ============================================================================
    # IMPORT COMPLET (HIGH-LEVEL)
    # ============================================================================
    
    def import_clients_from_csv(self, file_path: Path) -> Dict[str, Any]:
        """
        Importe les clients depuis un CSV
        
        Flux complet:
        1. Lire CSV
        2. Normaliser colonnes
        3. Nettoyer données
        4. Détecter doublons
        5. Convertir en objets Client
        6. Insérer en base
        
        Args:
            file_path: Chemin vers le CSV
        
        Returns:
            Rapport d'import {imported, duplicates, errors}
        """
        try:
            logger.info(f"📥 Import CSV: {file_path}")
            
            # 1. Lire
            df = self.read_csv(file_path)
            
            # 2. Normaliser colonnes
            df = self.normalize_columns(df, self.EXPECTED_CLIENT_COLUMNS)
            
            # 3. Nettoyer
            df, clean_report = self.clean_dataframe(df)
            
            # 4. Détecter doublons
            df, duplicates = self.detect_duplicates(df)
            
            # 5. Convertir
            clients = self.df_to_clients(df)
            
            # 6. Insérer
            nb_imported = 0
            errors = []
            
            for client in clients:
                try:
                    self.db.add_client(client)
                    nb_imported += 1
                except Exception as e:
                    logger.error(f"Erreur insertion {client.nom_complet()}: {e}")
                    errors.append(f"{client.nom_complet()}: {str(e)}")
            
            # Rapport
            report = {
                "filename": file_path.name,
                "nb_rows": clean_report["rows_before"],
                "nb_imported": nb_imported,
                "nb_duplicates": len(duplicates),
                "nb_errors": len(errors),
                "duplicates": duplicates,
                "errors": errors,
                "timestamp": datetime.now().isoformat(),
            }
            
            self.last_import_data = df
            self.last_import_metadata = report
            
            logger.info(f"✓ Import terminé: {nb_imported} clients importés, {len(duplicates)} doublons")
            
            return report
        
        except ImportException as e:
            logger.error(f"❌ Erreur import CSV: {e}")
            raise
    
    def import_clients_from_excel(self, file_path: Path, sheet_name: int = 0) -> Dict[str, Any]:
        """
        Importe les clients depuis un Excel (même logique que CSV)
        
        Args:
            file_path: Chemin vers le XLSX
            sheet_name: Index de la feuille
        
        Returns:
            Rapport d'import
        """
        try:
            logger.info(f"📥 Import Excel: {file_path} (sheet {sheet_name})")
            
            # 1. Lire
            df = self.read_excel(file_path, sheet_name)
            
            # 2. Normaliser colonnes
            df = self.normalize_columns(df, self.EXPECTED_CLIENT_COLUMNS)
            
            # 3. Nettoyer
            df, clean_report = self.clean_dataframe(df)
            
            # 4. Détecter doublons
            df, duplicates = self.detect_duplicates(df)
            
            # 5. Convertir
            clients = self.df_to_clients(df)
            
            # 6. Insérer
            nb_imported = 0
            errors = []
            
            for client in clients:
                try:
                    self.db.add_client(client)
                    nb_imported += 1
                except Exception as e:
                    logger.error(f"Erreur insertion {client.nom_complet()}: {e}")
                    errors.append(f"{client.nom_complet()}: {str(e)}")
            
            # Rapport
            report = {
                "filename": file_path.name,
                "nb_rows": clean_report["rows_before"],
                "nb_imported": nb_imported,
                "nb_duplicates": len(duplicates),
                "nb_errors": len(errors),
                "duplicates": duplicates,
                "errors": errors,
                "timestamp": datetime.now().isoformat(),
            }
            
            self.last_import_data = df
            self.last_import_metadata = report
            
            logger.info(f"✓ Import terminé: {nb_imported} clients importés, {len(duplicates)} doublons")
            
            return report
        
        except ImportException as e:
            logger.error(f"❌ Erreur import Excel: {e}")
            raise
    
    # ============================================================================
    # UTILITAIRES
    # ============================================================================
    
    def get_preview_data(self, df: pd.DataFrame, max_rows: int = 10) -> str:
        """
        Retourne une prévisualisation texte du DataFrame
        
        Args:
            df: DataFrame
            max_rows: Nombre de lignes à afficher
        
        Returns:
            Prévisualisation texte
        """
        return df.head(max_rows).to_string()
    
    def generate_import_report(self) -> str:
        """
        Génère un rapport d'import textuel
        
        Returns:
            Rapport formaté
        """
        meta = self.last_import_metadata
        report = f"""
╔════════════════════════════════════════════════════════════════╗
║                    RAPPORT D'IMPORT                           ║
╚════════════════════════════════════════════════════════════════╝

Fichier: {meta['filename']}
Timestamp: {meta['timestamp']}

STATISTIQUES:
  • Lignes lues: {meta['nb_rows']}
  • Importées: {meta['nb_imported']}
  • Doublons détectés: {meta['nb_duplicates']}
  • Erreurs: {meta['nb_errors']}

DOUBLONS:
{self._format_duplicates(meta['duplicates'])}

ERREURS:
{self._format_errors(meta['errors'])}
"""
        return report
    
    def _format_duplicates(self, duplicates: List[Dict]) -> str:
        """Formate les doublons pour affichage"""
        if not duplicates:
            return "  Aucun"
        return "\n".join([
            f"  • {d.get('prenom')} {d.get('nom')} (type: {d.get('type', 'interne')})"
            for d in duplicates[:10]
        ])
    
    def _format_errors(self, errors: List[str]) -> str:
        """Formate les erreurs pour affichage"""
        if not errors:
            return "  Aucune"
        return "\n".join([f"  • {e}" for e in errors[:10]])
