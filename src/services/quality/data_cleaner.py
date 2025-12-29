"""
DataCleaner - Nettoyage et audit des données
Détection doublons, outliers, NA, vérifications logiques
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime

from src.utils.logger import setup_logger
from src.utils.exceptions import CleaningException
from src.services.database.database_manager import DatabaseManager
from src import config

logger = setup_logger(__name__)


class DataCleaner:
    """
    Nettoyeur et auditeur de données pour SIGASC
    
    Responsabilités:
    - Détecter les doublons
    - Détecter les outliers (Z-score, IQR)
    - Détecter les NA et imputer
    - Vérifier la cohérence logique
    - Normaliser les données
    - Générer un rapport d'audit
    """
    
    def __init__(self, db: DatabaseManager):
        """
        Initialise le DataCleaner
        
        Args:
            db: DatabaseManager
        """
        self.db = db
        self.audit_results = {
            "timestamp": None,
            "nb_clients_checked": 0,
            "duplicates": [],
            "outliers": [],
            "missing_values": [],
            "logical_errors": [],
            "actions_taken": [],
        }
        
        logger.info("✓ DataCleaner initialisé")
    
    # ============================================================================
    # DÉTECTION DE DOUBLONS
    # ============================================================================
    
    def detect_duplicates(self, clients: Optional[List] = None) -> List[Dict[str, Any]]:
        """
        Détecte les doublons dans la base de données
        
        Returns:
            Liste des doublons trouvés {id1, id2, nom, prenom, type}
        """
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            duplicates = []
            
            # Parcourir tous les clients
            for i, client1 in enumerate(clients):
                for client2 in clients[i + 1:]:
                    # Vérifier si c'est un doublon
                    if (client1.nom.lower() == client2.nom.lower() and
                        client1.prenom.lower() == client2.prenom.lower()):
                        
                        duplicates.append({
                            "type": "doublon exact",
                            "id1": client1.id_client,
                            "id2": client2.id_client,
                            "nom": client1.nom,
                            "prenom": client1.prenom,
                            "age1": client1.age,
                            "age2": client2.age,
                            "revenu1": client1.revenu,
                            "revenu2": client2.revenu,
                        })
            
            logger.info(f"✓ Détection doublons: {len(duplicates)} trouvés")
            self.audit_results["duplicates"] = duplicates
            return duplicates
        
        except Exception as e:
            logger.error(f"❌ Erreur détection doublons: {e}")
            raise CleaningException(f"Erreur détection doublons: {e}")
    
    # ============================================================================
    # DÉTECTION D'OUTLIERS
    # ============================================================================
    
    def detect_outliers_zscore(self, column: str, threshold: float = 3.0, clients: Optional[List] = None) -> List[Dict[str, Any]]:
        """
        Détecte les outliers avec Z-score
        
        Args:
            column: Colonne à analyser (age, revenu, anciennete)
            threshold: Seuil Z-score (défaut 3)
        
        Returns:
            Liste des outliers
        """
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            
            # Extraire les valeurs
            if column == "age":
                values = [c.age for c in clients]
            elif column == "revenu":
                values = [c.revenu for c in clients]
            elif column == "anciennete":
                values = [c.anciennete for c in clients]
            else:
                return []
            
            values = np.array(values, dtype=float)
            
            # Calculer Z-score
            mean = np.mean(values)
            std = np.std(values)
            
            if std == 0:
                return []
            
            z_scores = np.abs((values - mean) / std)
            outliers = []
            
            for i, (client, z) in enumerate(zip(clients, z_scores)):
                if z > threshold:
                    outliers.append({
                        "type": f"outlier {column} (Z-score)",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "valeur": values[i],
                        "z_score": float(z),
                        "moyenne": float(mean),
                        "ecart_type": float(std),
                    })
            
            logger.info(f"✓ Détection outliers ({column}): {len(outliers)} trouvés")
            return outliers
        
        except Exception as e:
            logger.error(f"❌ Erreur détection outliers Z-score: {e}")
            return []
    
    def detect_outliers_iqr(self, column: str, multiplier: float = 1.5, clients: Optional[List] = None) -> List[Dict[str, Any]]:
        """
        Détecte les outliers avec IQR (Interquartile Range)
        
        Args:
            column: Colonne à analyser
            multiplier: Multiplicateur IQR (défaut 1.5)
        
        Returns:
            Liste des outliers
        """
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            
            # Extraire les valeurs
            if column == "age":
                values = [c.age for c in clients]
            elif column == "revenu":
                values = [c.revenu for c in clients]
            elif column == "anciennete":
                values = [c.anciennete for c in clients]
            else:
                return []
            
            values = np.array(values, dtype=float)
            
            # Calculer IQR
            q1 = np.percentile(values, 25)
            q3 = np.percentile(values, 75)
            iqr = q3 - q1
            
            lower_bound = q1 - multiplier * iqr
            upper_bound = q3 + multiplier * iqr
            
            outliers = []
            
            for client, value in zip(clients, values):
                if value < lower_bound or value > upper_bound:
                    outliers.append({
                        "type": f"outlier {column} (IQR)",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "valeur": float(value),
                        "q1": float(q1),
                        "q3": float(q3),
                        "iqr": float(iqr),
                        "limite_basse": float(lower_bound),
                        "limite_haute": float(upper_bound),
                    })
            
            logger.info(f"✓ Détection outliers IQR ({column}): {len(outliers)} trouvés")
            return outliers
        
        except Exception as e:
            logger.error(f"❌ Erreur détection outliers IQR: {e}")
            return []
    
    # ============================================================================
    # DÉTECTION DE VALEURS MANQUANTES
    # ============================================================================
    
    def detect_missing_values(self, clients: Optional[List] = None) -> List[Dict[str, Any]]:
        """
        Détecte les valeurs manquantes ou aberrantes
        
        Returns:
            Liste des anomalies
        """
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            missing = []
            
            for client in clients:
                issues = []
                
                # Nom/Prénom vides
                if not client.nom or not client.prenom:
                    issues.append("nom/prenom vide")
                
                # Âge invalide
                if client.age <= 0 or client.age > 150:
                    issues.append(f"âge invalide ({client.age})")
                
                # Revenu négatif
                if client.revenu < 0:
                    issues.append("revenu négatif")
                
                # Région vide
                if not client.region:
                    issues.append("région vide")
                
                # Ancienneté négative
                if client.anciennete < 0:
                    issues.append("ancienneté négative")
                
                if issues:
                    missing.append({
                        "type": "valeurs manquantes/invalides",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "problemes": issues,
                    })
            
            logger.info(f"✓ Détection NA/invalides: {len(missing)} trouvés")
            self.audit_results["missing_values"] = missing
            return missing
        
        except Exception as e:
            logger.error(f"❌ Erreur détection NA: {e}")
            return []
    
    # ============================================================================
    # VÉRIFICATIONS LOGIQUES
    # ============================================================================
    
    def check_logical_consistency(self, clients: Optional[List] = None) -> List[Dict[str, Any]]:
        """
        Vérifications logiques: cohérence entre colonnes
        
        Returns:
            Liste des incohérences
        """
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            errors = []
            
            for client in clients:
                # Un client de 20 ans avec 20 ans d'ancienneté = impossible
                if client.anciennete > client.age:
                    errors.append({
                        "type": "incohérence logique",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "probleme": f"Ancienneté ({client.anciennete}) > âge ({client.age})",
                    })
                
                # Score initial > 100 ou < 0
                if client.score_initial < 0 or client.score_initial > 100:
                    errors.append({
                        "type": "incohérence logique",
                        "id_client": client.id_client,
                        "nom": client.nom_complet(),
                        "probleme": f"Score initial invalide ({client.score_initial})",
                    })
            
            logger.info(f"✓ Vérifications logiques: {len(errors)} erreurs trouvées")
            self.audit_results["logical_errors"] = errors
            return errors
        
        except Exception as e:
            logger.error(f"❌ Erreur vérifications logiques: {e}")
            return []
    
    # ============================================================================
    # AUDIT COMPLET (HIGH-LEVEL)
    # ============================================================================
    
    def run_full_audit(self, region: Optional[str] = None, age: Optional[str] = None) -> Dict[str, Any]:
        """
        Lance un audit complet
        
        Flux:
        1. Détection doublons
        2. Détection outliers (Z-score + IQR)
        3. Détection NA/invalides
        4. Vérifications logiques
        
        Returns:
            Résultats complets d'audit
        """
        try:
            logger.info("🔍 Lancement audit complet...")

            # Default: run on all clients, apply optional filters
            clients = self.db.get_all_clients()
            if region and region not in ("Toutes", "Tous", None):
                clients = [c for c in clients if getattr(c, 'region', None) == region]
            if age and age not in ("Tous", "Toutes", None):
                age_str = str(age)
                if "+" in age_str:
                    try:
                        lower = int(age_str.replace('+', '').split()[0])
                        clients = [c for c in clients if getattr(c, 'age', 0) >= lower]
                    except Exception:
                        pass
                elif '-' in age_str:
                    try:
                        parts = age_str.split('-')
                        low = int(parts[0])
                        high = int(parts[1])
                        clients = [c for c in clients if low <= getattr(c, 'age', 0) <= high]
                    except Exception:
                        pass
            self.audit_results["timestamp"] = datetime.now().isoformat()
            self.audit_results["nb_clients_checked"] = len(clients)

            # 1. Doublons
            duplicates = self.detect_duplicates(clients=clients)

            # 2. Outliers
            outliers_age = self.detect_outliers_zscore("age", clients=clients)
            outliers_revenu = self.detect_outliers_iqr("revenu", clients=clients)
            all_outliers = outliers_age + outliers_revenu
            self.audit_results["outliers"] = all_outliers

            # 3. NA/invalides
            missing = self.detect_missing_values(clients=clients)

            # 4. Vérifications logiques
            logical_errors = self.check_logical_consistency(clients=clients)

            # Résumé
            total_issues = len(duplicates) + len(all_outliers) + len(missing) + len(logical_errors)

            logger.info(f"✓ Audit terminé: {total_issues} anomalies détectées")

            return self.audit_results

        except Exception as e:
            logger.error(f"❌ Erreur audit complet: {e}")
            raise CleaningException(f"Erreur audit: {e}")
    
    # ============================================================================
    # NETTOYAGE (ACTIONS)
    # ============================================================================
    
    def remove_duplicates_keep_first(self) -> int:
        """
        Supprime les doublons (garde le premier)
        
        Returns:
            Nombre de doublons supprimés
        """
        try:
            duplicates = self.detect_duplicates()
            deleted_count = 0
            
            deleted_ids = set()
            
            for dup in duplicates:
                # Supprimer le 2e
                if dup["id2"] not in deleted_ids:
                    self.db.delete_client(dup["id2"])
                    deleted_count += 1
                    deleted_ids.add(dup["id2"])
            
            logger.info(f"✓ {deleted_count} doublons supprimés")
            self.audit_results["actions_taken"].append(f"Suppression de {deleted_count} doublons")
            return deleted_count
        
        except Exception as e:
            logger.error(f"❌ Erreur suppression doublons: {e}")
            raise CleaningException(f"Erreur suppression doublons: {e}")
    
    def fix_logical_errors(self) -> int:
        """
        Corrige les erreurs logiques (au mieux)
        
        Returns:
            Nombre de corrections
        """
        try:
            errors = self.check_logical_consistency()
            fixed_count = 0
            
            for error in errors:
                try:
                    client = self.db.get_client(error["id_client"])
                    if client:
                        # Correction: ancienneté > âge → mettre ancienneté = âge - 1
                        if client.anciennete > client.age:
                            client.anciennete = max(0, client.age - 1)
                            self.db.update_client(client)
                            fixed_count += 1
                        
                        # Correction: score invalide → ramener entre 0-100
                        if client.score_initial < 0:
                            client.score_initial = 0
                            self.db.update_client(client)
                            fixed_count += 1
                        elif client.score_initial > 100:
                            client.score_initial = 100
                            self.db.update_client(client)
                            fixed_count += 1
                
                except Exception as e:
                    logger.warning(f"Erreur correction client {error['id_client']}: {e}")
            
            logger.info(f"✓ {fixed_count} erreurs logiques corrigées")
            self.audit_results["actions_taken"].append(f"Correction de {fixed_count} erreurs logiques")
            return fixed_count
        
        except Exception as e:
            logger.error(f"❌ Erreur correction erreurs logiques: {e}")
            return 0
    
    # ============================================================================
    # UTILITAIRES
    # ============================================================================
    
    def get_audit_summary(self) -> str:
        """Retourne un résumé texte de l'audit"""
        results = self.audit_results
        
        summary = f"""
╔════════════════════════════════════════════════════════════════╗
║                  RÉSUMÉ AUDIT QUALITÉ                         ║
╚════════════════════════════════════════════════════════════════╝

Timestamp: {results['timestamp']}
Clients vérifiés: {results['nb_clients_checked']}

ANOMALIES DÉTECTÉES:
  • Doublons: {len(results['duplicates'])}
  • Outliers: {len(results['outliers'])}
  • NA/Invalides: {len(results['missing_values'])}
  • Erreurs logiques: {len(results['logical_errors'])}
  
TOTAL ANOMALIES: {len(results['duplicates']) + len(results['outliers']) + len(results['missing_values']) + len(results['logical_errors'])}

ACTIONS PRISES:
{chr(10).join([f"  • {action}" for action in results['actions_taken']]) if results['actions_taken'] else "  Aucune"}
"""
        return summary
