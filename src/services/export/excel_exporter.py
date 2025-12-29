"""
ExcelExporter - Exportation des données en Excel
Crée des fichiers XLSX avec clients, scores, anomalies
"""

import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.utils.logger import setup_logger
from src.services.database.database_manager import DatabaseManager
from src.services.analytics.analyzer import Analyzer
from src.services.scoring.scoring_model import ScoringModel
from src.services.anomaly.anomaly_detector import AnomalyDetector
from src import config

logger = setup_logger(__name__)


class ExcelExporter:
    """
    Exporteur Excel pour SIGASC
    
    Responsabilités:
    - Exporter les clients en Excel
    - Exporter les scores en Excel
    - Exporter les anomalies en Excel
    - Exporter rapport complet multi-feuilles
    """
    
    def __init__(self, db: DatabaseManager):
        """Initialise l'exporteur"""
        self.db = db
        self.analyzer = Analyzer(db)
        self.scoring_model = ScoringModel(db)
        self.anomaly_detector = AnomalyDetector(db)
        logger.info("✓ ExcelExporter initialisé")
    
    # ============================================================================
    # EXPORT CLIENTS
    # ============================================================================
    
    def export_clients(self, output_path: Optional[Path] = None) -> Path:
        """
        Exporte tous les clients en Excel
        
        Args:
            output_path: Chemin de sauvegarde (optional)
        
        Returns:
            Chemin du fichier créé
        """
        try:
            clients = self.db.get_all_clients()
            
            data = []
            for client in clients:
                data.append({
                    "ID": client.id_client,
                    "Nom": client.nom,
                    "Prénom": client.prenom,
                    "Âge": client.age,
                    "Sexe": client.sexe,
                    "Revenu (€)": client.revenu,
                    "Région": client.region,
                    "Ancienneté (ans)": client.anciennete,
                    "Score initial": client.score_initial,
                })
            
            df = pd.DataFrame(data)
            
            if output_path is None:
                output_path = config.EXPORTS_DIR / f"clients_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            # Créer le répertoire s'il n'existe pas
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            df.to_excel(output_path, index=False, sheet_name="Clients")
            
            logger.info(f"✓ Excel clients exporté: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"❌ Erreur export clients: {e}")
            raise
    
    # ============================================================================
    # EXPORT SCORES
    # ============================================================================
    
    def export_scores(self, output_path: Optional[Path] = None) -> Path:
        """
        Exporte tous les scores en Excel
        
        Args:
            output_path: Chemin de sauvegarde (optional)
        
        Returns:
            Chemin du fichier créé
        """
        try:
            scores = self.db.get_all_scores()
            
            data = []
            for score in scores:
                client = self.db.get_client(score.id_client)
                data.append({
                    "ID Client": score.id_client,
                    "Nom": client.nom_complet() if client else "N/A",
                    "Score": round(score.score_final, 2),
                    "Niveau de risque": score.niveau_risque,
                    "Date du scoring": score.date_score,
                })
            
            df = pd.DataFrame(data)
            
            if output_path is None:
                output_path = config.EXPORTS_DIR / f"scores_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            df.to_excel(output_path, index=False, sheet_name="Scores")
            
            logger.info(f"✓ Excel scores exporté: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"❌ Erreur export scores: {e}")
            raise
    
    # ============================================================================
    # EXPORT ANOMALIES
    # ============================================================================
    
    def export_anomalies(self, anomalies: list, output_path: Optional[Path] = None) -> Path:
        """
        Exporte les anomalies en Excel
        
        Args:
            anomalies: Liste des anomalies
            output_path: Chemin de sauvegarde (optional)
        
        Returns:
            Chemin du fichier créé
        """
        try:
            data = []
            for anom in anomalies:
                data.append({
                    "ID Client": anom["id_client"],
                    "Nom": anom["nom"],
                    "Type": anom["type"],
                    "Sévérité": anom["severite"],
                    "Message": anom["message"],
                    "Valeur": anom.get("valeur", "N/A"),
                    "Date": anom["date"],
                })
            
            df = pd.DataFrame(data)
            
            if output_path is None:
                output_path = config.EXPORTS_DIR / f"anomalies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            df.to_excel(output_path, index=False, sheet_name="Anomalies")
            
            logger.info(f"✓ Excel anomalies exporté: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"❌ Erreur export anomalies: {e}")
            raise
    
    # ============================================================================
    # EXPORT COMPLET
    # ============================================================================
    
    def export_complete_report(self, output_path: Optional[Path] = None) -> Path:
        """
        Exporte un rapport complet multi-feuilles
        
        Args:
            output_path: Chemin de sauvegarde (optional)
        
        Returns:
            Chemin du fichier créé
        """
        try:
            logger.info("📊 Génération du rapport Excel complet...")
            
            if output_path is None:
                output_path = config.EXPORTS_DIR / f"rapport_complet_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # FEUILLE 1: Clients
                clients = self.db.get_all_clients()
                clients_data = []
                for client in clients:
                    clients_data.append({
                        "ID": client.id_client,
                        "Nom": client.nom,
                        "Prénom": client.prenom,
                        "Âge": client.age,
                        "Sexe": client.sexe,
                        "Revenu (€)": client.revenu,
                        "Région": client.region,
                        "Ancienneté": client.anciennete,
                    })
                pd.DataFrame(clients_data).to_excel(writer, sheet_name="Clients", index=False)
                
                # FEUILLE 2: Scores
                scores = self.db.get_all_scores()
                scores_data = []
                for score in scores:
                    client = self.db.get_client(score.id_client)
                    scores_data.append({
                        "ID": score.id_client,
                        "Nom": client.nom_complet() if client else "N/A",
                        "Score": round(score.score_final, 2),
                        "Risque": score.niveau_risque,
                        "Date": score.date_score,
                    })
                pd.DataFrame(scores_data).to_excel(writer, sheet_name="Scores", index=False)
                
                # FEUILLE 3: Statistiques
                stats = self.analyzer.get_basic_stats()
                stats_data = {
                    "Métrique": [
                        "Nombre de clients",
                        "Âge moyen",
                        "Revenu moyen",
                        "Revenu total",
                    ],
                    "Valeur": [
                        len(clients),
                        f"{stats.get('age', {}).get('moyenne', 0):.1f}",
                        f"{stats.get('revenu', {}).get('moyenne', 0):,.0f}€",
                        f"{stats.get('revenu', {}).get('total', 0):,.0f}€",
                    ]
                }
                pd.DataFrame(stats_data).to_excel(writer, sheet_name="Statistiques", index=False)
                
                # FEUILLE 4: Anomalies
                anom_report = self.anomaly_detector.detect_all_anomalies()
                anom_data = []
                for anom in anom_report.get("anomalies", []):
                    anom_data.append({
                        "ID": anom["id_client"],
                        "Nom": anom["nom"],
                        "Type": anom["type"],
                        "Sévérité": anom["severite"],
                        "Message": anom["message"],
                    })
                pd.DataFrame(anom_data).to_excel(writer, sheet_name="Anomalies", index=False)
            
            logger.info(f"✓ Rapport complet exporté: {output_path}")
            return output_path
        
        except Exception as e:
            logger.error(f"❌ Erreur export complet: {e}")
            raise
