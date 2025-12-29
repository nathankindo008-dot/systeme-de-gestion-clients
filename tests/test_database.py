"""
Tests unitaires pour DatabaseManager
Exécuter avec: pytest tests/test_database.py -v
"""

import pytest
import sqlite3
from pathlib import Path
from datetime import datetime

from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client, Transaction, ScoreRecord
from src.utils.exceptions import DatabaseException


@pytest.fixture
def temp_db(tmp_path):
    """Fixture: base de données temporaire pour les tests"""
    db_path = tmp_path / "test.db"
    db = DatabaseManager(db_path)
    yield db
    db.close()


class TestDatabaseManager:
    """Tests DatabaseManager"""
    
    def test_init(self, temp_db):
        """Test initialisation"""
        assert temp_db.db_path.exists()
        assert temp_db.connection is not None
    
    # ============================================================================
    # Tests CLIENTS
    # ============================================================================
    
    def test_add_client(self, temp_db):
        """Test ajout client"""
        client = Client(
            nom="Dupont",
            prenom="Jean",
            age=35,
            sexe="M",
            revenu=50000.0,
            region="Île-de-France",
            anciennete=5,
        )
        client_id = temp_db.add_client(client)
        assert client_id > 0
    
    def test_get_client(self, temp_db):
        """Test récupération client"""
        client = Client(
            nom="Martin",
            prenom="Marie",
            age=28,
            sexe="F",
            revenu=45000.0,
            region="Provence-Alpes-Côte d'Azur",
            anciennete=3,
        )
        client_id = temp_db.add_client(client)
        
        retrieved = temp_db.get_client(client_id)
        assert retrieved is not None
        assert retrieved.nom == "Martin"
        assert retrieved.prenom == "Marie"
        assert retrieved.age == 28
    
    def test_get_all_clients(self, temp_db):
        """Test récupération tous clients"""
        # Ajouter 3 clients
        for i in range(3):
            client = Client(
                nom=f"Client{i}",
                prenom="Test",
                age=30 + i,
                sexe="M",
                revenu=50000.0,
                region="Île-de-France",
                anciennete=i,
            )
            temp_db.add_client(client)
        
        all_clients = temp_db.get_all_clients()
        assert len(all_clients) == 3
    
    def test_update_client(self, temp_db):
        """Test mise à jour client"""
        client = Client(
            nom="Durand",
            prenom="Pierre",
            age=40,
            sexe="M",
            revenu=60000.0,
            region="Rhône-Alpes",
            anciennete=10,
        )
        client_id = temp_db.add_client(client)
        
        # Mettre à jour
        client.id_client = client_id
        client.age = 41
        client.revenu = 65000.0
        updated = temp_db.update_client(client)
        assert updated is True
        
        # Vérifier
        retrieved = temp_db.get_client(client_id)
        assert retrieved.age == 41
        assert retrieved.revenu == 65000.0
    
    def test_delete_client(self, temp_db):
        """Test suppression client"""
        client = Client(
            nom="Deleted",
            prenom="Client",
            age=25,
            sexe="F",
            revenu=40000.0,
            region="Île-de-France",
            anciennete=1,
        )
        client_id = temp_db.add_client(client)
        
        deleted = temp_db.delete_client(client_id)
        assert deleted is True
        
        retrieved = temp_db.get_client(client_id)
        assert retrieved is None
    
    def test_get_clients_by_region(self, temp_db):
        """Test filtre par région"""
        client1 = Client(nom="C1", prenom="A", age=30, sexe="M", revenu=50000.0,
                        region="Île-de-France", anciennete=2)
        client2 = Client(nom="C2", prenom="B", age=35, sexe="F", revenu=60000.0,
                        region="Bretagne", anciennete=3)
        client3 = Client(nom="C3", prenom="C", age=40, sexe="M", revenu=70000.0,
                        region="Île-de-France", anciennete=5)
        
        temp_db.add_client(client1)
        temp_db.add_client(client2)
        temp_db.add_client(client3)
        
        idf_clients = temp_db.get_clients_by_region("Île-de-France")
        assert len(idf_clients) == 2
    
    def test_get_clients_by_age_range(self, temp_db):
        """Test filtre par tranche d'âge"""
        client1 = Client(nom="C1", prenom="A", age=20, sexe="M", revenu=30000.0,
                        region="Île-de-France", anciennete=1)
        client2 = Client(nom="C2", prenom="B", age=35, sexe="F", revenu=50000.0,
                        region="Île-de-France", anciennete=3)
        client3 = Client(nom="C3", prenom="C", age=55, sexe="M", revenu=80000.0,
                        region="Île-de-France", anciennete=10)
        
        temp_db.add_client(client1)
        temp_db.add_client(client2)
        temp_db.add_client(client3)
        
        range_clients = temp_db.get_clients_by_age_range(25, 45)
        assert len(range_clients) == 1
        assert range_clients[0].prenom == "B"
    
    def test_search_clients(self, temp_db):
        """Test recherche par nom"""
        client1 = Client(nom="Dupont", prenom="Jean", age=30, sexe="M", revenu=50000.0,
                        region="Île-de-France", anciennete=2)
        client2 = Client(nom="Martin", prenom="Jean", age=35, sexe="F", revenu=60000.0,
                        region="Île-de-France", anciennete=3)
        
        temp_db.add_client(client1)
        temp_db.add_client(client2)
        
        results = temp_db.search_clients("Jean")
        assert len(results) == 2
    
    # ============================================================================
    # Tests TRANSACTIONS
    # ============================================================================
    
    def test_add_transaction(self, temp_db):
        """Test ajout transaction"""
        # Ajouter client d'abord
        client = Client(nom="C1", prenom="A", age=30, sexe="M", revenu=50000.0,
                       region="Île-de-France", anciennete=2)
        client_id = temp_db.add_client(client)
        
        # Ajouter transaction
        trans = Transaction(
            id_client=client_id,
            montant=100.0,
            type_op="Achat",
        )
        trans_id = temp_db.add_transaction(trans)
        assert trans_id > 0
    
    def test_get_transactions_by_client(self, temp_db):
        """Test récupération transactions client"""
        # Ajouter client
        client = Client(nom="C1", prenom="A", age=30, sexe="M", revenu=50000.0,
                       region="Île-de-France", anciennete=2)
        client_id = temp_db.add_client(client)
        
        # Ajouter 2 transactions
        for i in range(2):
            trans = Transaction(
                id_client=client_id,
                montant=100.0 + i * 50,
                type_op="Achat",
            )
            temp_db.add_transaction(trans)
        
        transactions = temp_db.get_transactions_by_client(client_id)
        assert len(transactions) == 2
    
    # ============================================================================
    # Tests SCORING
    # ============================================================================
    
    def test_add_score(self, temp_db):
        """Test ajout score"""
        # Ajouter client
        client = Client(nom="C1", prenom="A", age=30, sexe="M", revenu=50000.0,
                       region="Île-de-France", anciennete=2)
        client_id = temp_db.add_client(client)
        
        # Ajouter score
        score = ScoreRecord(
            id_client=client_id,
            score_final=65.5,
            niveau_risque="MOYEN",
        )
        score_id = temp_db.add_score(score)
        assert score_id > 0
    
    def test_get_score(self, temp_db):
        """Test récupération score"""
        client = Client(nom="C1", prenom="A", age=30, sexe="M", revenu=50000.0,
                       region="Île-de-France", anciennete=2)
        client_id = temp_db.add_client(client)
        
        score = ScoreRecord(
            id_client=client_id,
            score_final=75.0,
            niveau_risque="MOYEN",
        )
        temp_db.add_score(score)
        
        retrieved = temp_db.get_score(client_id)
        assert retrieved is not None
        assert retrieved.score_final == 75.0
        assert retrieved.niveau_risque == "MOYEN"
    
    def test_get_stats(self, temp_db):
        """Test statistiques globales"""
        # Ajouter 2 clients, 1 transaction, 1 score
        for i in range(2):
            client = Client(nom=f"C{i}", prenom="A", age=30, sexe="M", revenu=50000.0,
                           region="Île-de-France", anciennete=2)
            client_id = temp_db.add_client(client)
            
            trans = Transaction(id_client=client_id, montant=100.0, type_op="Achat")
            temp_db.add_transaction(trans)
            
            if i == 0:
                score = ScoreRecord(id_client=client_id, score_final=50.0, niveau_risque="BAS")
                temp_db.add_score(score)
        
        stats = temp_db.get_stats()
        assert stats["nb_clients"] == 2
        assert stats["nb_transactions"] == 2
        assert stats["nb_scores"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
