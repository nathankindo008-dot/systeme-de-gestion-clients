"""
Repository Pattern pour SIGASC
Encapsule l'accès aux données
"""

from typing import List, Optional
from src.domain.models import Client, Transaction, ScoreRecord
from src.services.database.database_manager import DatabaseManager
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class ClientRepository:
    """Repository pour l'entité Client"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def save(self, client: Client) -> int:
        """Crée ou met à jour un client"""
        if client.id_client is None:
            return self.db.add_client(client)
        else:
            self.db.update_client(client)
            return client.id_client
    
    def find_by_id(self, id_client: int) -> Optional[Client]:
        """Récupère un client par ID"""
        return self.db.get_client(id_client)
    
    def find_all(self) -> List[Client]:
        """Récupère tous les clients"""
        return self.db.get_all_clients()
    
    def find_by_region(self, region: str) -> List[Client]:
        """Récupère clients par région"""
        return self.db.get_clients_by_region(region)
    
    def find_by_age_range(self, min_age: int, max_age: int) -> List[Client]:
        """Récupère clients par tranche d'âge"""
        return self.db.get_clients_by_age_range(min_age, max_age)
    
    def find_by_risk_level(self, risk_level: str) -> List[Client]:
        """Récupère clients par niveau de risque"""
        return self.db.get_clients_by_risk_level(risk_level)
    
    def search(self, search_term: str) -> List[Client]:
        """Recherche clients"""
        return self.db.search_clients(search_term)
    
    def delete(self, id_client: int) -> bool:
        """Supprime un client"""
        return self.db.delete_client(id_client)
    
    def count(self) -> int:
        """Retourne le nombre total de clients"""
        return len(self.find_all())


class TransactionRepository:
    """Repository pour l'entité Transaction"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def save(self, transaction: Transaction) -> int:
        """Crée une transaction"""
        return self.db.add_transaction(transaction)
    
    def find_by_client(self, id_client: int) -> List[Transaction]:
        """Récupère transactions d'un client"""
        return self.db.get_transactions_by_client(id_client)


class ScoreRepository:
    """Repository pour l'entité ScoreRecord"""
    
    def __init__(self, db: DatabaseManager):
        self.db = db
    
    def save(self, score: ScoreRecord) -> int:
        """Crée ou met à jour un score"""
        return self.db.add_score(score)
    
    def find_by_client(self, id_client: int) -> Optional[ScoreRecord]:
        """Récupère le score d'un client"""
        return self.db.get_score(id_client)
    
    def find_all(self) -> List[ScoreRecord]:
        """Récupère tous les scores"""
        return self.db.get_all_scores()
