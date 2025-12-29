"""
ScoreExplainer - Explainabilité du score
Génère une explication humaine du score d'un client
"""

from src.utils.logger import setup_logger
from src.services.database.database_manager import DatabaseManager

logger = setup_logger(__name__)


class ScoreExplainer:
    """
    Expliqueur de scores
    Génère des explications humaines et compréhensibles
    """
    
    def __init__(self, db: DatabaseManager):
        """Initialise l'explicateur"""
        self.db = db
    
    def explain_score(self, client_id: int) -> str:
        """
        Génère une explication détaillée du score d'un client
        
        Args:
            client_id: ID du client
        
        Returns:
            Explication formatée
        """
        try:
            client = self.db.get_client(client_id)
            score_record = self.db.get_score(client_id)
            
            if not client or not score_record:
                return "Score non disponible"
            
            details = score_record.details if hasattr(score_record, 'details') else {}
            
            explanation = f"""
╔════════════════════════════════════════════════════════════════╗
║           EXPLICATION DU SCORE                                ║
║           {client.nom_complet()}
╚════════════════════════════════════════════════════════════════╝

SCORE FINAL: {score_record.score_final:.1f}/100
NIVEAU DE RISQUE: {score_record.niveau_risque}

DÉCOMPOSITION DU SCORE:
"""
            
            # Détailler chaque composante
            if isinstance(details, dict):
                age_score = details.get("age", 0)
                explanation += f"""
  👤 ÂGE ({client.age} ans)
     Score: {age_score:.1f}/20
"""
                if client.age < 25:
                    explanation += "     → Client jeune (risque légèrement élevé)"
                elif 25 <= client.age < 65:
                    explanation += "     → Âge favorable (bon profil)"
                else:
                    explanation += "     → Client plus âgé (légèrement plus risqué)"
                
                revenu_score = details.get("revenu", 0)
                explanation += f"""
  💰 REVENU ({client.revenu:,.0f}€)
     Score: {revenu_score:.1f}/25
"""
                if client.revenu < 40000:
                    explanation += "     → Revenu faible (risque augmenté)"
                elif 40000 <= client.revenu < 60000:
                    explanation += "     → Revenu moyen (acceptable)"
                else:
                    explanation += "     → Revenu élevé (bon profil)"
                
                anciennete_score = details.get("anciennete", 0)
                explanation += f"""
  📅 ANCIENNETÉ ({client.anciennete} ans)
     Score: {anciennete_score:.1f}/20
"""
                if client.anciennete < 1:
                    explanation += "     → Nouveau client (suivi recommandé)"
                elif client.anciennete < 5:
                    explanation += "     → Client établi (bon)"
                else:
                    explanation += "     → Client fidèle (excellent)"
                
                nb_trans = details.get("nb_transactions", 0)
                explanation += f"""
  📊 ACTIVITÉ ({int(nb_trans)} transactions)
     Score: {nb_trans:.1f}/20
"""
                if int(nb_trans) == 0:
                    explanation += "     → Pas d'activité (risque élevé)"
                elif int(nb_trans) < 15:
                    explanation += "     → Activité modérée"
                else:
                    explanation += "     → Bonne activité (bon signe)"
                
                montant_score = details.get("montant_moyen", 0)
                explanation += f"""
  💵 MONTANTS MOYENS
     Score: {montant_score:.1f}/15
     → Montants reflétant la fiabilité des transactions
"""
            
            # Conclusion
            explanation += f"""
RECOMMANDATIONS:
"""
            
            if score_record.niveau_risque == "BAS":
                explanation += """
  ✓ Ce client présente un profil fiable
  ✓ Approuver les demandes sans hésitation
  ✓ Proposer des conditions favorables
"""
            elif score_record.niveau_risque == "MOYEN":
                explanation += """
  ⚠️ Ce client présente un risque modéré
  ⚠️ Vérifier les demandes spécifiques
  ⚠️ Demander des justificatifs supplémentaires
"""
            else:
                explanation += """
  ⛔ Ce client présente un profil à risque
  ⛔ Refuser les demandes ou exiger garanties
  ⛔ Effectuer un audit complémentaire
"""
            
            return explanation
        
        except Exception as e:
            logger.error(f"❌ Erreur explication score: {e}")
            return f"Erreur: {str(e)}"
