"""
ScoringModel - Modèle de scoring basé sur des règles et pondérations
Calcul du score final et classification en niveaux de risque
"""

import numpy as np
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime

from src.utils.logger import setup_logger
from src.utils.exceptions import ScoringException
from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client, ScoreRecord
from src import config

logger = setup_logger(__name__)


class ScoringModel:
    """
    Modèle de scoring pour SIGASC
    
    Responsabilités:
    - Calculer un score basé sur des règles métier
    - Classer les clients en niveaux de risque
    - Expliquer la décomposition du score
    - Stocker les scores en base de données
    """
    
    def __init__(self, db: DatabaseManager):
        """
        Initialise le ScoringModel
        
        Args:
            db: DatabaseManager
        """
        self.db = db
        self.weights = config.SCORING_WEIGHTS  # Poids définis dans config
        logger.info("✓ ScoringModel initialisé")
    
    # ============================================================================
    # CALCUL DU SCORE
    # ============================================================================
    
    def calculate_score(self, client: Client) -> Tuple[float, Dict[str, float]]:
        """
        Calcule le score d'un client
        
        Formule:
        - Score âge (0-20) : moins de risque si plus vieux
        - Score revenu (0-25) : moins de risque si revenu stable/élevé
        - Score ancienneté (0-20) : moins de risque si ancien client
        - Score transactions (0-20) : moins de risque si beaucoup de transactions
        - Score montant moyen (0-15) : moins de risque si montants importants
        
        Args:
            client: Objet Client
        
        Returns:
            (score_final, détails_par_composante)
        """
        try:
            details = {}
            
            # 1. SCORE ÂGE (0-20)
            # Moins de risque si plus vieux (25-65 ans = risque faible)
            age_score = self._calculate_age_score(client.age)
            details["age"] = age_score
            
            # 2. SCORE REVENU (0-25)
            # Moins de risque si revenu élevé (>50k = risque faible)
            revenu_score = self._calculate_revenu_score(client.revenu)
            details["revenu"] = revenu_score
            
            # 3. SCORE ANCIENNETÉ (0-20)
            # Moins de risque si client ancien (>5 ans = risque faible)
            anciennete_score = self._calculate_anciennete_score(client.anciennete)
            details["anciennete"] = anciennete_score
            
            # 4. SCORE TRANSACTIONS (0-20)
            # Moins de risque si beaucoup de transactions
            transactions = self.db.get_transactions_by_client(client.id_client)
            transaction_score = self._calculate_transaction_score(len(transactions))
            details["nb_transactions"] = transaction_score
            
            # 5. SCORE MONTANT MOYEN (0-15)
            # Moins de risque si montants importants
            montant_score = self._calculate_montant_score(transactions)
            details["montant_moyen"] = montant_score
            
            # Score final (somme de tous les scores)
            score_final = age_score + revenu_score + anciennete_score + transaction_score + montant_score
            
            # Normaliser entre 0-100
            score_final = min(100, max(0, score_final))
            
            logger.info(f"✓ Score calculé pour {client.nom_complet()}: {score_final:.1f}")
            
            return score_final, details
        
        except Exception as e:
            logger.error(f"❌ Erreur calcul score: {e}")
            raise ScoringException(f"Erreur calcul score: {e}")
    
    # ============================================================================
    # SOUS-SCORES
    # ============================================================================
    
    def _calculate_age_score(self, age: int) -> float:
        """
        Calcule le score par rapport à l'âge
        Moins de risque si entre 25-65 ans
        
        Returns: score entre 0-20
        """
        if age < 18:
            return 0  # Très risqué
        elif age < 25:
            return 3  # Risqué
        elif age < 35:
            return 10  # Moyen-risque
        elif age < 50:
            return 15  # Bon
        elif age < 65:
            return 18  # Très bon
        else:
            return 12  # Légèrement plus risqué (retraité)
    
    def _calculate_revenu_score(self, revenu: float) -> float:
        """
        Calcule le score par rapport au revenu
        Moins de risque si revenu stable/élevé
        
        Returns: score entre 0-25
        """
        if revenu <= 0:
            return 0  # Pas de revenu
        elif revenu < 25000:
            return 5  # Faible revenu
        elif revenu < 40000:
            return 12  # Revenu moyen
        elif revenu < 60000:
            return 18  # Bon revenu
        elif revenu < 80000:
            return 22  # Très bon revenu
        else:
            return 25  # Excellent revenu
    
    def _calculate_anciennete_score(self, anciennete: int) -> float:
        """
        Calcule le score par rapport à l'ancienneté
        Moins de risque si client ancien
        
        Returns: score entre 0-20
        """
        if anciennete < 1:
            return 3  # Nouveau client
        elif anciennete < 3:
            return 8  # Client récent
        elif anciennete < 5:
            return 12  # Client établi
        elif anciennete < 10:
            return 16  # Client loyal
        else:
            return 20  # Client très loyal
    
    def _calculate_transaction_score(self, nb_transactions: int) -> float:
        """
        Calcule le score par rapport au nombre de transactions
        Plus de transactions = moins de risque
        
        Returns: score entre 0-20
        """
        if nb_transactions == 0:
            return 0
        elif nb_transactions < 5:
            return 5
        elif nb_transactions < 15:
            return 10
        elif nb_transactions < 30:
            return 15
        else:
            return 20
    
    def _calculate_montant_score(self, transactions: List) -> float:
        """
        Calcule le score par rapport aux montants des transactions
        Montants importants = moins de risque
        
        Returns: score entre 0-15
        """
        if not transactions:
            return 0
        
        montants = [t.montant for t in transactions]
        montant_moyen = np.mean(montants)
        
        if montant_moyen < 50:
            return 0
        elif montant_moyen < 200:
            return 5
        elif montant_moyen < 500:
            return 10
        else:
            return 15
    
    # ============================================================================
    # CLASSIFICATION EN NIVEAUX DE RISQUE
    # ============================================================================
    
    def get_risk_level(self, score: float) -> str:
        """
        Retourne le niveau de risque basé sur le score
        
        Args:
            score: Score entre 0-100
        
        Returns:
            "BAS", "MOYEN" ou "ÉLEVÉ"
        """
        if score >= 67:
            return "BAS"
        elif score >= 33:
            return "MOYEN"
        else:
            return "ÉLEVÉ"
    
    def get_risk_level_details(self, score: float) -> Dict[str, Any]:
        """
        Retourne les détails du niveau de risque
        
        Args:
            score: Score entre 0-100
        
        Returns:
            Dict avec niveau, description, actions recommandées
        """
        risk_level = self.get_risk_level(score)
        
        details_map = {
            "BAS": {
                "niveau": "BAS",
                "score_range": "67-100",
                "description": "Client fiable avec peu de risque",
                "couleur": "#51cf66",  # Vert
                "actions": [
                    "Approuver les demandes",
                    "Offrir des conditions favorables",
                    "Proposer des produits premium",
                ]
            },
            "MOYEN": {
                "niveau": "MOYEN",
                "score_range": "33-66",
                "description": "Client avec risque modéré",
                "couleur": "#ffa500",  # Orange
                "actions": [
                    "Vérifier les demandes",
                    "Demander des justificatifs",
                    "Surveillance régulière",
                ]
            },
            "ÉLEVÉ": {
                "niveau": "ÉLEVÉ",
                "score_range": "0-32",
                "description": "Client à haut risque",
                "couleur": "#ff6b6b",  # Rouge
                "actions": [
                    "Refuser les demandes",
                    "Audit complémentaire",
                    "Suivi spécial",
                ]
            }
        }
        
        return details_map.get(risk_level, {})
    
    # ============================================================================
    # SCORING COMPLET (HIGH-LEVEL)
    # ============================================================================
    
    def score_all_clients(self) -> Dict[str, Any]:
        """
        Calcule les scores pour TOUS les clients et les sauvegarde en base
        
        Returns:
            Rapport de scoring {nb_scored, nb_bas, nb_moyen, nb_eleve}
        """
        try:
            logger.info("🎯 Scoring de tous les clients en cours...")
            
            clients = self.db.get_all_clients()
            report = {
                "timestamp": datetime.now().isoformat(),
                "nb_clients": len(clients),
                "nb_scored": 0,
                "nb_bas": 0,
                "nb_moyen": 0,
                "nb_eleve": 0,
                "errors": [],
            }
            
            for client in clients:
                try:
                    # Calculer le score
                    score, details = self.calculate_score(client)
                    risk_level = self.get_risk_level(score)
                    
                    # Créer l'objet ScoreRecord
                    score_record = ScoreRecord(
                        id_client=client.id_client,
                        score_final=score,
                        niveau_risque=risk_level,
                        date_score=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        details=details,
                    )
                    
                    # Sauvegarder en base
                    self.db.add_score(score_record)
                    
                    # Compter
                    report["nb_scored"] += 1
                    if risk_level == "BAS":
                        report["nb_bas"] += 1
                    elif risk_level == "MOYEN":
                        report["nb_moyen"] += 1
                    else:
                        report["nb_eleve"] += 1
                
                except Exception as e:
                    logger.warning(f"Erreur scoring {client.nom_complet()}: {e}")
                    report["errors"].append(f"{client.nom_complet()}: {str(e)}")
            
            logger.info(f"✓ Scoring terminé: {report['nb_scored']} clients traités")
            return report
        
        except Exception as e:
            logger.error(f"❌ Erreur scoring complet: {e}")
            raise ScoringException(f"Erreur scoring complet: {e}")
    
    def score_client(self, client_id: int) -> Optional[Dict[str, Any]]:
        """
        Calcule le score d'un client spécifique et le sauvegarde
        
        Args:
            client_id: ID du client
        
        Returns:
            Résultat du scoring avec détails
        """
        try:
            client = self.db.get_client(client_id)
            if not client:
                return None
            
            score, details = self.calculate_score(client)
            risk_level = self.get_risk_level(score)
            
            # Sauvegarder
            score_record = ScoreRecord(
                id_client=client_id,
                score_final=score,
                niveau_risque=risk_level,
                date_score=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                details=details,
            )
            self.db.add_score(score_record)
            
            return {
                "id_client": client_id,
                "nom": client.nom_complet(),
                "score": score,
                "risque": risk_level,
                "details": details,
            }
        
        except Exception as e:
            logger.error(f"❌ Erreur scoring client {client_id}: {e}")
            return None
    
    # ============================================================================
    # RAPPORTS
    # ============================================================================
    
    def get_scoring_report(self) -> str:
        """Retourne un rapport récapitulatif du scoring"""
        try:
            scores = self.db.get_all_scores()
            
            if not scores:
                return "Aucun score calculé"
            
            nb_bas = sum(1 for s in scores if s.niveau_risque == "BAS")
            nb_moyen = sum(1 for s in scores if s.niveau_risque == "MOYEN")
            nb_eleve = sum(1 for s in scores if s.niveau_risque == "ÉLEVÉ")
            
            report = f"""
╔════════════════════════════════════════════════════════════════╗
║              RAPPORT DE SCORING                               ║
╚════════════════════════════════════════════════════════════════╝

Clients scorés: {len(scores)}

DISTRIBUTION DES RISQUES:
  • BAS (67-100):       {nb_bas:3d} clients ({nb_bas/len(scores)*100:5.1f}%) ✓
  • MOYEN (33-66):      {nb_moyen:3d} clients ({nb_moyen/len(scores)*100:5.1f}%) ⚠️
  • ÉLEVÉ (0-32):       {nb_eleve:3d} clients ({nb_eleve/len(scores)*100:5.1f}%) ⛔

STATISTIQUES:
  • Score moyen: {np.mean([s.score_final for s in scores]):.1f}
  • Score médian: {np.median([s.score_final for s in scores]):.1f}
  • Écart-type: {np.std([s.score_final for s in scores]):.1f}
"""
            
            return report
        
        except Exception as e:
            logger.error(f"❌ Erreur rapport scoring: {e}")
            return f"Erreur: {str(e)}"


