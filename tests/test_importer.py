"""
Tests unitaires pour DataImporter
Exécuter avec: pytest tests/test_importer.py -v
"""

import pytest
import pandas as pd
from pathlib import Path
import tempfile

from src.services.ingest.data_importer import DataImporter
from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client
from src.utils.exceptions import ImportException


@pytest.fixture
def temp_db(tmp_path):
    """Fixture: base de données temporaire"""
    db_path = tmp_path / "test.db"
    db = DatabaseManager(db_path)
    yield db
    db.close()


@pytest.fixture
def importer(temp_db):
    """Fixture: DataImporter avec BD temporaire"""
    return DataImporter(temp_db)


@pytest.fixture
def sample_csv(tmp_path):
    """Fixture: fichier CSV de test"""
    csv_content = """nom,prenom,age,sexe,revenu,region,anciennete,score_initial
Dupont,Jean,35,M,50000,Île-de-France,5,0
Martin,Marie,28,F,45000,Bretagne,3,0
Durand,Pierre,42,M,60000,Occitanie,8,0
"""
    csv_path = tmp_path / "clients.csv"
    csv_path.write_text(csv_content, encoding="utf-8")
    return csv_path


class TestDataImporter:
    """Tests DataImporter"""
    
    def test_init(self, importer, temp_db):
        """Test initialisation"""
        assert importer.db == temp_db
        assert importer.last_import_data is None
    
    def test_read_csv(self, importer, sample_csv):
        """Test lecture CSV"""
        df = importer.read_csv(sample_csv)
        assert len(df) == 3
        assert "nom" in df.columns
        assert "prenom" in df.columns
    
    def test_normalize_columns(self, importer, sample_csv):
        """Test normalisation colonnes"""
        df = importer.read_csv(sample_csv)
        df = importer.normalize_columns(df, importer.EXPECTED_CLIENT_COLUMNS)
        
        assert "nom" in df.columns
        assert "age" in df.columns
    
    def test_clean_dataframe(self, importer, sample_csv):
        """Test nettoyage DataFrame"""
        df = importer.read_csv(sample_csv)
        df, report = importer.clean_dataframe(df)
        
        assert report["rows_before"] == 3
        assert report["rows_after"] <= 3
        assert report["na_dropped"] >= 0
    
    def test_detect_duplicates(self, importer, temp_db):
        """Test détection doublons"""
        # Ajouter un client existant
        client = Client(nom="Dupont", prenom="Jean", age=35, sexe="M", 
                       revenu=50000, region="Île-de-France", anciennete=5)
        temp_db.add_client(client)
        
        # Créer un DataFrame avec ce client en doublon
        df = pd.DataFrame({
            "nom": ["Dupont", "Martin"],
            "prenom": ["Jean", "Marie"],
            "age": [35, 28],
            "sexe": ["M", "F"],
            "revenu": [50000, 45000],
            "region": ["Île-de-France", "Bretagne"],
            "anciennete": [5, 3],
            "score_initial": [0, 0],
        })
        
        df_clean, duplicates = importer.detect_duplicates(df)
        
        # Un doublon externe doit être détecté
        assert len(duplicates) >= 1
        assert len(df_clean) < len(df)
    
    def test_df_to_clients(self, importer, sample_csv):
        """Test conversion DataFrame -> Clients"""
        df = importer.read_csv(sample_csv)
        df = importer.normalize_columns(df, importer.EXPECTED_CLIENT_COLUMNS)
        
        clients = importer.df_to_clients(df)
        
        assert len(clients) == 3
        assert all(isinstance(c, Client) for c in clients)
        assert clients[0].nom == "Dupont"
        assert clients[0].age == 35
    
    def test_import_clients_from_csv(self, importer, temp_db, sample_csv):
        """Test import complet CSV"""
        report = importer.import_clients_from_csv(sample_csv)
        
        assert report["nb_imported"] == 3
        assert report["nb_duplicates"] == 0
        assert report["nb_errors"] == 0
        
        # Vérifier que les clients sont en base
        all_clients = temp_db.get_all_clients()
        assert len(all_clients) == 3
    
    def test_import_with_duplicates(self, importer, temp_db, sample_csv):
        """Test import avec doublons"""
        # Premier import
        report1 = importer.import_clients_from_csv(sample_csv)
        assert report1["nb_imported"] == 3
        
        # Deuxième import (même fichier)
        report2 = importer.import_clients_from_csv(sample_csv)
        assert report2["nb_duplicates"] > 0
        
        # Vérifier qu'il n'y a toujours que 3 clients
        all_clients = temp_db.get_all_clients()
        assert len(all_clients) == 3
    
    def test_generate_import_report(self, importer, sample_csv):
        """Test génération rapport"""
        importer.import_clients_from_csv(sample_csv)
        report = importer.generate_import_report()
        
        assert "RAPPORT D'IMPORT" in report
        assert "3" in report
        assert "clients.csv" in report


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
