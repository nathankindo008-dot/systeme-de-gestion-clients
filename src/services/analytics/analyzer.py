"""
Analyzer - Analyses statistiques
Moyennes, médianes, variances, répartitions, tableaux croisés
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from src.utils.logger import setup_logger
from src.utils.exceptions import CleaningException
from src.services.database.database_manager import DatabaseManager

logger = setup_logger(__name__)


class Analyzer:
    """
    Analyseur statistique pour SIGASC
    
    Responsabilités:
    - Calculer moyennes, médianes, variances
    - Générer répartitions (sexe, région, âge)
    - Créer tableaux croisés
    - Analyser les transactions
    """
    
    def __init__(self, db: DatabaseManager):
        """
        Initialise l'Analyzer
        
        Args:
            db: DatabaseManager
        """
        self.db = db
        logger.info("✓ Analyzer initialisé")
    
    # ============================================================================
    # STATISTIQUES DE BASE
    # ============================================================================
    
    def get_basic_stats(self, region: Optional[str] = None, age: Optional[str] = None, clients: Optional[List] = None) -> Dict[str, Any]:
        """Retourne les statistiques de base.

        Accepts optional `region` and `age` filters or a pre-fetched `clients` list.
        Backwards compatible when called without arguments.
        """
        try:
            if clients is None:
                clients = self.db.get_all_clients()

            # Apply region filter if provided
            if region and region not in ("Toutes", "Tous", "All", None):
                clients = [c for c in clients if getattr(c, 'region', None) == region]

            # Apply age filter if provided (formats: 'Tous'|'18-30'|'30-50'|'50+' etc.)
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

            if not clients:
                return {}

            ages = [c.age for c in clients]
            revenus = [c.revenu for c in clients]
            anciennetes = [c.anciennete for c in clients]
            
            stats = {
                "nb_clients": len(clients),
                "age": {
                    "moyenne": np.mean(ages),
                    "mediane": np.median(ages),
                    "variance": np.var(ages),
                    "ecart_type": np.std(ages),
                    "min": np.min(ages),
                    "max": np.max(ages),
                },
                "revenu": {
                    "moyenne": np.mean(revenus),
                    "mediane": np.median(revenus),
                    "variance": np.var(revenus),
                    "ecart_type": np.std(revenus),
                    "min": np.min(revenus),
                    "max": np.max(revenus),
                    "total": np.sum(revenus),
                },
                "anciennete": {
                    "moyenne": np.mean(anciennetes),
                    "mediane": np.median(anciennetes),
                    "variance": np.var(anciennetes),
                    "ecart_type": np.std(anciennetes),
                    "min": np.min(anciennetes),
                    "max": np.max(anciennetes),
                },
            }
            
            logger.info(f"✓ Stats de base calculées (region={region}, age={age})")
            return stats
        
        except Exception as e:
            logger.error(f"❌ Erreur calcul stats: {e}")
            raise CleaningException(f"Erreur calcul stats: {e}")
    
    # ============================================================================
    # RÉPARTITIONS
    # ============================================================================
    
    def get_distribution_by_sexe(self, clients: Optional[List] = None) -> Dict[str, int]:
        """Retourne la répartition par sexe. Accepts optional `clients` list."""
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            distribution = {}

            for client in clients:
                distribution[client.sexe] = distribution.get(client.sexe, 0) + 1

            logger.info(f"✓ Distribution sexe: {distribution}")
            return distribution

        except Exception as e:
            logger.error(f"❌ Erreur distribution sexe: {e}")
            return {}
    
    def get_distribution_by_region(self, clients: Optional[List] = None) -> Dict[str, int]:
        """Retourne la répartition par région. Accepts optional `clients` list."""
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            distribution = {}

            for client in clients:
                distribution[client.region] = distribution.get(client.region, 0) + 1

            # Trier par nombre décroissant
            distribution = dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True))

            logger.info(f"✓ Distribution région: {distribution}")
            return distribution

        except Exception as e:
            logger.error(f"❌ Erreur distribution région: {e}")
            return {}
    
    def get_distribution_by_age_group(self, clients: Optional[List] = None) -> Dict[str, int]:
        """Retourne la répartition par tranche d'âge. Accepts optional `clients` list."""
        try:
            if clients is None:
                clients = self.db.get_all_clients()
            distribution = {
                "18-25": 0,
                "26-35": 0,
                "36-45": 0,
                "46-55": 0,
                "56-65": 0,
                "65+": 0,
            }

            for client in clients:
                if client.age < 26:
                    distribution["18-25"] += 1
                elif client.age < 36:
                    distribution["26-35"] += 1
                elif client.age < 46:
                    distribution["36-45"] += 1
                elif client.age < 56:
                    distribution["46-55"] += 1
                elif client.age < 66:
                    distribution["56-65"] += 1
                else:
                    distribution["65+"] += 1

            logger.info(f"✓ Distribution par âge: {distribution}")
            return distribution

        except Exception as e:
            logger.error(f"❌ Erreur distribution âge: {e}")
            return {}
    
    # ============================================================================
    # TABLEAUX CROISÉS
    # ============================================================================
    
    def get_crosstab_sexe_region(self, clients: Optional[List] = None) -> pd.DataFrame:
        """Retourne un tableau croisé sexe vs région"""
        try:
            if clients is None:
                clients = self.db.get_all_clients()

            data = [
                {
                    "sexe": client.sexe,
                    "region": client.region,
                    "revenu": client.revenu,
                }
                for client in clients
            ]
            
            df = pd.DataFrame(data)
            crosstab = pd.crosstab(df["sexe"], df["region"], margins=True)
            
            logger.info(f"✓ Tableau croisé sexe/région généré")
            return crosstab
        
        except Exception as e:
            logger.error(f"❌ Erreur tableau croisé: {e}")
            return pd.DataFrame()
    
    def get_average_revenu_by_region(self, clients: Optional[List] = None) -> Dict[str, float]:
        """Retourne le revenu moyen par région. Accepts optional `clients` list."""
        try:
            if clients is None:
                clients = self.db.get_all_clients()

            revenu_by_region = {}
            for client in clients:
                if client.region not in revenu_by_region:
                    revenu_by_region[client.region] = []
                revenu_by_region[client.region].append(client.revenu)

            result = {
                region: np.mean(revenus)
                for region, revenus in revenu_by_region.items()
            }

            # Trier par revenu décroissant
            result = dict(sorted(result.items(), key=lambda x: x[1], reverse=True))

            logger.info(f"✓ Revenu moyen par région calculé")
            return result

        except Exception as e:
            logger.error(f"❌ Erreur revenu par région: {e}")
            return {}
    
    def get_average_revenu_by_sexe(self, clients: Optional[List] = None) -> Dict[str, float]:
        """Retourne le revenu moyen par sexe. Accepts optional `clients` list."""
        try:
            if clients is None:
                clients = self.db.get_all_clients()

            revenu_by_sexe = {}
            for client in clients:
                if client.sexe not in revenu_by_sexe:
                    revenu_by_sexe[client.sexe] = []
                revenu_by_sexe[client.sexe].append(client.revenu)

            result = {
                sexe: np.mean(revenus)
                for sexe, revenus in revenu_by_sexe.items()
            }

            logger.info(f"✓ Revenu moyen par sexe calculé")
            return result

        except Exception as e:
            logger.error(f"❌ Erreur revenu par sexe: {e}")
            return {}
    
    # ============================================================================
    # ANALYSE TRANSACTIONS
    # ============================================================================
    
    def get_transaction_stats(self, clients: Optional[List] = None) -> Dict[str, Any]:
        """Retourne les stats sur les transactions. Accepts optional `clients` list to limit scope."""
        try:
            transactions = []

            if clients is None:
                clients = self.db.get_all_clients()

            for client in clients:
                client_transactions = self.db.get_transactions_by_client(client.id_client)
                transactions.extend(client_transactions)

            if not transactions:
                return {
                    "nb_transactions": 0,
                    "montant_total": 0,
                    "montant_moyen": 0,
                    "montant_max": 0,
                    "montant_min": 0,
                }

            montants = [t.montant for t in transactions]

            return {
                "nb_transactions": len(transactions),
                "montant_total": np.sum(montants),
                "montant_moyen": np.mean(montants),
                "montant_max": np.max(montants),
                "montant_min": np.min(montants),
                "montant_mediane": np.median(montants),
            }

        except Exception as e:
            logger.error(f"❌ Erreur stats transactions: {e}")
            return {}
    
    # ============================================================================
    # CONVERSION EN DATAFRAME
    # ============================================================================
    
    def get_clients_dataframe(self) -> pd.DataFrame:
        """Retourne tous les clients sous forme de DataFrame"""
        try:
            clients = self.db.get_all_clients()
            
            data = [
                {
                    "id_client": client.id_client,
                    "nom": client.nom,
                    "prenom": client.prenom,
                    "age": client.age,
                    "sexe": client.sexe,
                    "revenu": client.revenu,
                    "region": client.region,
                    "anciennete": client.anciennete,
                    "score_initial": client.score_initial,
                }
                for client in clients
            ]
            
            return pd.DataFrame(data)
        
        except Exception as e:
            logger.error(f"❌ Erreur conversion DataFrame: {e}")
            return pd.DataFrame()
    
    # ============================================================================
    # RÉSUMÉ FORMATÉ
    # ============================================================================
    
    def get_summary_report(self, region: Optional[str] = None, age: Optional[str] = None) -> str:
        """Retourne un rapport récapitulatif formaté.

        Accepts optional `region` and `age` filters to produce a filtered report.
        """
        try:
            # Fetch and filter clients according to provided filters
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

            stats = self.get_basic_stats(region=region, age=age, clients=clients)
            dist_sexe = self.get_distribution_by_sexe(clients=clients)
            dist_region = self.get_distribution_by_region(clients=clients)
            dist_age = self.get_distribution_by_age_group(clients=clients)
            rev_region = self.get_average_revenu_by_region(clients=clients)
            trans_stats = self.get_transaction_stats(clients=clients)
            
            report = f"""
╔════════════════════════════════════════════════════════════════╗
║              RAPPORT ANALYTIQUE SIGASC                        ║
╚════════════════════════════════════════════════════════════════╝

📊 STATISTIQUES GÉNÉRALES
  • Clients: {stats.get('nb_clients', 0)}
  • Transactions: {trans_stats.get('nb_transactions', 0)}

👤 ÂGE
  • Moyenne: {stats.get('age', {}).get('moyenne', 0):.1f}
  • Médiane: {stats.get('age', {}).get('mediane', 0):.1f}
  • Min-Max: {stats.get('age', {}).get('min', 0):.0f} - {stats.get('age', {}).get('max', 0):.0f}

💰 REVENU
  • Moyenne: {stats.get('revenu', {}).get('moyenne', 0):,.0f}€
  • Médiane: {stats.get('revenu', {}).get('mediane', 0):,.0f}€
  • Total: {stats.get('revenu', {}).get('total', 0):,.0f}€

👥 RÉPARTITION PAR SEXE
{chr(10).join([f"  • {sexe}: {nb}" for sexe, nb in dist_sexe.items()])}

🗺️  TOP 5 RÉGIONS
{chr(10).join([f"  • {region}: {nb} clients" for region, nb in list(dist_region.items())[:5]])}

📈 REVENU MOYEN PAR RÉGION (TOP 3)
{chr(10).join([f"  • {region}: {revenu:,.0f}€" for region, revenu in list(rev_region.items())[:3]])}
"""
            
            return report
        
        except Exception as e:
            logger.error(f"❌ Erreur génération rapport: {e}")
            return "Erreur lors de la génération du rapport"
