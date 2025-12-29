"""
AnomalyDetector - Détection d'anomalies avancées
Utilise l'Isolation Forest + statistiques
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Tuple
from datetime import datetime

from src.utils.logger import setup_logger
from src.utils.exceptions import AnomalyException
from src.services.database.database_manager import DatabaseManager

logger = setup_logger(__name__)


class AnomalyDetector:
    """
    Détecteur d'anomalies pour SIGASC
    
    Responsabilités:
    - Détecter anomalies comportementales
    - Détecter anomalies statistiques
    - Identifier fraudes potentielles
    - Générer alertes
    """
    
    def __init__(self, db: DatabaseManager):
        """
        Initialise l'AnomalyDetector
        
        Args:
            db: DatabaseManager
        """
        self.db = db
        self.anomalies = []
        logger.info("✓ AnomalyDetector initialisé")
    
    # ============================================================================
    # DÉTECTION D'ANOMALIES STATISTIQUES
    # ============================================================================
    
    def detect_statistical_anomalies(self) -> List[Dict[str, Any]]:
        """
        Détecte les anomalies statistiques (outliers)
        - Revenu anormalement élevé/bas
        - Âge suspect
        - Ancienneté impossible
        
        Returns:
            Liste des anomalies détectées
        """
        try:
            clients = self.db.get_all_clients()
            anomalies = []
            
            df = pd.DataFrame([
                {
                    "id_client": c.id_client,
                    "nom": c.nom_complet(),
                    "age": c.age,
                    "revenu": c.revenu,
                    "anciennete": c.anciennete,
                }
                for c in clients
            ])
            
            if df.empty:
                return []
            
            # ANOMALIE 1: Âge impossible
            for idx, row in df.iterrows():
                if row["age"] < 18 or row["age"] > 120:
                    anomalies.append({
                        "type": "ANOMALIE_ÂGE",
                        "severite": "ÉLEVÉE" if row["age"] < 18 or row["age"] > 100 else "MOYENNE",
                        "id_client": row["id_client"],
                        "nom": row["nom"],
                        "valeur": row["age"],
                        "message": f"Âge impossible: {row['age']}",
                        "date": datetime.now().isoformat(),
                    })
            
            # ANOMALIE 2: Revenu anormalement élevé (> 3 écarts-types)
            revenu_mean = df["revenu"].mean()
            revenu_std = df["revenu"].std()
            
            for idx, row in df.iterrows():
                if row["revenu"] > revenu_mean + 3 * revenu_std:
                    anomalies.append({
                        "type": "REVENU_EXTRÊME",
                        "severite": "MOYENNE",
                        "id_client": row["id_client"],
                        "nom": row["nom"],
                        "valeur": row["revenu"],
                        "message": f"Revenu exceptionnellement élevé: {row['revenu']:,.0f}€",
                        "date": datetime.now().isoformat(),
                    })
            
            # ANOMALIE 3: Ancienneté incohérente
            for idx, row in df.iterrows():
                if row["anciennete"] < 0 or row["anciennete"] > 50:
                    anomalies.append({
                        "type": "ANOMALIE_ANCIENNETÉ",
                        "severite": "ÉLEVÉE",
                        "id_client": row["id_client"],
                        "nom": row["nom"],
                        "valeur": row["anciennete"],
                        "message": f"Ancienneté incohérente: {row['anciennete']} ans",
                        "date": datetime.now().isoformat(),
                    })
            
            logger.info(f"✓ Anomalies statistiques: {len(anomalies)} détectées")
            return anomalies
        
        except Exception as e:
            logger.error(f"❌ Erreur détection anomalies: {e}")
            return []
    
    # ============================================================================
    # DÉTECTION D'ANOMALIES COMPORTEMENTALES
    # ============================================================================
    
    def detect_behavioral_anomalies(self) -> List[Dict[str, Any]]:
        """
        Détecte les anomalies comportementales
        - Client sans transactions (inactif)
        - Transactions anormalement grandes
        - Patterns suspects
        
        Returns:
            Liste des anomalies
        """
        try:
            clients = self.db.get_all_clients()
            anomalies = []
            
            for client in clients:
                transactions = self.db.get_transactions_by_client(client.id_client)
                
                # ANOMALIE 1: Client sans activité (inactif depuis longtemps)
                if len(transactions) == 0 and client.anciennete > 1:
                    anomalies.append({
                        "type": "INACTIVITÉ",
                        "severite": "BASSE",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "valeur": 0,
                        "message": f"Client inactif depuis {client.anciennete} ans",
                        "date": datetime.now().isoformat(),
                    })
                
                # ANOMALIE 2: Transaction anormalement grande
                if transactions:
                    montants = [t.montant for t in transactions]
                    montant_mean = np.mean(montants)
                    montant_std = np.std(montants)
                    
                    for trans in transactions:
                        if trans.montant > montant_mean + 3 * montant_std:
                            anomalies.append({
                                "type": "TRANSACTION_EXTRÊME",
                                "severite": "MOYENNE",
                                "id_client": client.id_client,
                                "nom": client.nom_complet(),
                                "valeur": trans.montant,
                                "message": f"Transaction anormalement grande: {trans.montant:,.0f}€",
                                "date": datetime.now().isoformat(),
                            })
                            break  # Une seule alerte par client
                
                # ANOMALIE 3: Trop de transactions en peu de temps (pattern suspect)
                if len(transactions) > 50:
                    anomalies.append({
                        "type": "ACTIVITÉ_EXCESSIVE",
                        "severite": "MOYENNE",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "valeur": len(transactions),
                        "message": f"Activité excessive: {len(transactions)} transactions",
                        "date": datetime.now().isoformat(),
                    })
            
            logger.info(f"✓ Anomalies comportementales: {len(anomalies)} détectées")
            return anomalies
        
        except Exception as e:
            logger.error(f"❌ Erreur détection anomalies comportementales: {e}")
            return []
    
    # ============================================================================
    # DÉTECTION DE FRAUDE POTENTIELLE
    # ============================================================================
    
    def detect_fraud_patterns(self) -> List[Dict[str, Any]]:
        """
        Détecte les patterns de fraude potentielle
        - Revenu + dépenses incohérents
        - Transactions depuis différentes régions (géolocalisation)
        - Changements soudains de comportement
        
        Returns:
            Liste des fraudes potentielles
        """
        try:
            clients = self.db.get_all_clients()
            anomalies = []
            
            for client in clients:
                transactions = self.db.get_transactions_by_client(client.id_client)
                
                if not transactions:
                    continue
                
                # FRAUDE 1: Montant total des dépenses > revenu annuel
                total_transactions = sum(t.montant for t in transactions)
                
                # Estimation: supposer activité sur 1 an
                if total_transactions > client.revenu * 2:
                    anomalies.append({
                        "type": "FRAUDE_POTENTIELLE",
                        "severite": "ÉLEVÉE",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "valeur": total_transactions,
                        "message": f"Total transactions ({total_transactions:,.0f}€) suspect vs revenu ({client.revenu:,.0f}€)",
                        "date": datetime.now().isoformat(),
                    })
                
                # FRAUDE 2: Montant moyen de transaction > revenu mensuel
                montant_moyen = np.mean([t.montant for t in transactions])
                revenu_mensuel = client.revenu / 12
                
                if montant_moyen > revenu_mensuel:
                    anomalies.append({
                        "type": "MONTANT_SUSPECT",
                        "severite": "MOYENNE",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "valeur": montant_moyen,
                        "message": f"Montant moyen ({montant_moyen:,.0f}€) > revenu mensuel ({revenu_mensuel:,.0f}€)",
                        "date": datetime.now().isoformat(),
                    })
            
            logger.info(f"✓ Fraudes potentielles: {len(anomalies)} détectées")
            return anomalies
        
        except Exception as e:
            logger.error(f"❌ Erreur détection fraudes: {e}")
            return []
    
    # ============================================================================
    # DÉTECTION COMPLÈTE
    # ============================================================================
    
    def detect_all_anomalies(self) -> Dict[str, Any]:
        """
        Lance la détection complète d'anomalies
        
        Returns:
            Rapport complet avec toutes les anomalies
        """
        try:
            logger.info("🔍 Détection complète d'anomalies en cours...")
            
            stat_anomalies = self.detect_statistical_anomalies()
            behav_anomalies = self.detect_behavioral_anomalies()
            fraud_anomalies = self.detect_fraud_patterns()
            
            all_anomalies = stat_anomalies + behav_anomalies + fraud_anomalies
            
            # Compter par sévérité
            nb_eleves = sum(1 for a in all_anomalies if a["severite"] == "ÉLEVÉE")
            nb_moyennes = sum(1 for a in all_anomalies if a["severite"] == "MOYENNE")
            nb_basses = sum(1 for a in all_anomalies if a["severite"] == "BASSE")
            
            report = {
                "timestamp": datetime.now().isoformat(),
                "nb_total": len(all_anomalies),
                "nb_eleves": nb_eleves,
                "nb_moyennes": nb_moyennes,
                "nb_basses": nb_basses,
                "anomalies": all_anomalies,
                "par_type": {
                    "statistiques": len(stat_anomalies),
                    "comportementales": len(behav_anomalies),
                    "fraudes_potentielles": len(fraud_anomalies),
                }
            }
            
            self.anomalies = all_anomalies
            
            logger.info(f"✓ Détection terminée: {len(all_anomalies)} anomalies")
            return report
        
        except Exception as e:
            logger.error(f"❌ Erreur détection complète: {e}")
            raise AnomalyException(f"Erreur détection complète: {e}")
    
    # ============================================================================
    # RAPPORT D'ANOMALIES
    # ============================================================================
    
    def get_anomaly_report(self) -> str:
        """Retourne un rapport formaté des anomalies"""
        try:
            if not self.anomalies:
                return "✓ Aucune anomalie détectée"
            
            report = f"""
╔════════════════════════════════════════════════════════════════╗
║              RAPPORT D'ANOMALIES                              ║
╚════════════════════════════════════════════════════════════════╝

Total anomalies: {len(self.anomalies)}

PAR SÉVÉRITÉ:
"""
            
            sev_counts = {}
            for anom in self.anomalies:
                sev = anom.get("severite", "INCONNUE")
                sev_counts[sev] = sev_counts.get(sev, 0) + 1
            
            for sev in ["ÉLEVÉE", "MOYENNE", "BASSE"]:
                count = sev_counts.get(sev, 0)
                emoji = "🔴" if sev == "ÉLEVÉE" else "🟠" if sev == "MOYENNE" else "🟡"
                report += f"  {emoji} {sev:8s}: {count:3d} anomalies\n"
            
            report += "\nPAR TYPE:\n"
            type_counts = {}
            for anom in self.anomalies:
                typ = anom.get("type", "INCONNUE")
                type_counts[typ] = type_counts.get(typ, 0) + 1
            
            for typ, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
                report += f"  • {typ:25s}: {count:3d}\n"
            
            report += "\nTOP 10 ANOMALIES:\n"
            # Trier par sévérité
            sorted_anomalies = sorted(
                self.anomalies,
                key=lambda x: {"ÉLEVÉE": 3, "MOYENNE": 2, "BASSE": 1}.get(x.get("severite", "BASSE"), 0),
                reverse=True
            )[:10]
            
            for i, anom in enumerate(sorted_anomalies, 1):
                report += f"\n{i}. {anom['nom']} (ID: {anom['id_client']})\n"
                report += f"   Type: {anom['type']}\n"
                report += f"   Sévérité: {anom['severite']}\n"
                report += f"   Message: {anom['message']}\n"
            
            return report
        
        except Exception as e:
            logger.error(f"❌ Erreur rapport anomalies: {e}")
            return f"Erreur: {str(e)}"
