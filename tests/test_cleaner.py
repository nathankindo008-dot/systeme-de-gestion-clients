"""
Tests unitaires pour DataCleaner
Exécuter avec: pytest tests/test_cleaner.py -v
"""

import pytest
from pathlib import Path
from src.services.quality.data_cleaner import DataCleaner
from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client


@pytest.fixture
def temp_db(tmp_path):
    """Fixture: base de données temporaire"""
    db_path = tmp_path / "test.db"
    db = DatabaseManager(db_path)
    yield db
    db.close()


@pytest.fixture
def cleaner(temp_db):
    """Fixture: DataCleaner"""
    return DataCleaner(temp_db)


class TestDataCleaner:
    """Tests DataCleaner"""
    
    def test_init(self, cleaner):
        """Test initialisation"""
        assert cleaner.audit_results["nb_clients_checked"] == 0
    
    def test_detect_duplicates_no_duplicates(self, cleaner, temp_db):
        """Test détection doublons (aucun)"""
        client1 = Client(nom="Dupont", prenom="Jean", age=35, sexe="M", revenu=50000, region="Île-de-France", anciennete=5)
        client2 = Client(nom="Martin", prenom="Marie", age=28, sexe="F", revenu=45000, region="Bretagne", anciennete=3)
        
        temp_db.add_client(client1)
        temp_db.add_client(client2)
        
        duplicates = cleaner.detect_duplicates()
        assert len(duplicates) == 0
    
    def test_detect_duplicates_with_duplicates(self, cleaner, temp_db):
        """Test détection doublons (avec doublons)"""
        from datetime import datetime, timedelta
        
        client1 = Client(nom="Dupont", prenom="Jean", age=35, sexe="M", revenu=50000, region="Île-de-France", anciennete=5)
        # Utiliser une date différente pour éviter la contrainte UNIQUE
        client2 = Client(nom="Dupont", prenom="Jean", age=36, sexe="M", revenu=51000, region="Île-de-France", anciennete=6)
        client2.date_creation = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        
        temp_db.add_client(client1)
        temp_db.add_client(client2)
        
        duplicates = cleaner.detect_duplicates()
        assert len(duplicates) == 1
        assert duplicates[0]["nom"] == "Dupont"
    
    def test_detect_outliers_zscore(self, cleaner, temp_db):
        """Test détection outliers Z-score"""
        # Ajouter des clients avec un revenu normal
        for i in range(5):
            client = Client(nom=f"Client{i}", prenom="Test", age=30, sexe="M", revenu=50000, region="Île-de-France", anciennete=5)
            temp_db.add_client(client)
        
        # Ajouter un outlier
        outlier = Client(nom="Riche", prenom="Test", age=30, sexe="M", revenu=500000, region="Île-de-France", anciennete=5)
        temp_db.add_client(outlier)
        
        outliers = cleaner.detect_outliers_zscore("revenu", threshold=2.0)
        assert len(outliers) > 0
    
    def test_detect_missing_values(self, cleaner, temp_db):
        """Test détection NA"""
        # Utiliser des valeurs valides pour la contrainte CHECK mais vides/invalides pour le nettoyage
        client = Client(nom="", prenom="Test", age=0, sexe="M", revenu=0, region="", anciennete=5)
        temp_db.add_client(client)
        
        missing = cleaner.detect_missing_values()
        assert len(missing) > 0
    
    def test_check_logical_consistency(self, cleaner, temp_db):
        """Test vérifications logiques"""
        client = Client(nom="Test", prenom="Test", age=20, sexe="M", revenu=50000, region="Île-de-France", anciennete=25)
        temp_db.add_client(client)
        
        errors = cleaner.check_logical_consistency()
        assert len(errors) > 0  # Ancienneté > âge
    
    def test_run_full_audit(self, cleaner, temp_db):
        """Test audit complet"""
        client = Client(nom="Test", prenom="Test", age=30, sexe="M", revenu=50000, region="Île-de-France", anciennete=5)
        temp_db.add_client(client)
        
        results = cleaner.run_full_audit()
        assert results["nb_clients_checked"] == 1
        assert isinstance(results["duplicates"], list)
        assert isinstance(results["outliers"], list)
    
    def test_remove_duplicates(self, cleaner, temp_db):
        """Test suppression doublons"""
        from datetime import datetime, timedelta
        
        client1 = Client(nom="Dupont", prenom="Jean", age=35, sexe="M", revenu=50000, region="Île-de-France", anciennete=5)
        # Utiliser une date différente pour éviter la contrainte UNIQUE
        client2 = Client(nom="Dupont", prenom="Jean", age=36, sexe="M", revenu=51000, region="Île-de-France", anciennete=6)
        client2.date_creation = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
        
        id1 = temp_db.add_client(client1)
        id2 = temp_db.add_client(client2)
        
        deleted = cleaner.remove_duplicates_keep_first()
        assert deleted > 0
        
        # Vérifier qu'un client a été supprimé
        remaining = temp_db.get_all_clients()
        assert len(remaining) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
