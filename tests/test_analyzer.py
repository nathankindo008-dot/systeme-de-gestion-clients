"""
Tests unitaires pour Analyzer et Visualizer
Exécuter avec: pytest tests/test_analyzer.py -v
"""

import pytest
from src.services.analytics.analyzer import Analyzer
from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client


@pytest.fixture
def temp_db(tmp_path):
    """Fixture: base de données temporaire"""
    db_path = tmp_path / "test.db"
    db = DatabaseManager(db_path)
    
    # Ajouter des données de test
    for i in range(5):
        client = Client(
            nom=f"Client{i}",
            prenom="Test",
            age=25 + i * 10,
            sexe="M" if i % 2 == 0 else "F",
            revenu=40000 + i * 10000,
            region="Île-de-France" if i % 2 == 0 else "Bretagne",
            anciennete=i + 1,
        )
        db.add_client(client)
    
    yield db
    db.close()


@pytest.fixture
def analyzer(temp_db):
    """Fixture: Analyzer"""
    return Analyzer(temp_db)


class TestAnalyzer:
    """Tests Analyzer"""
    
    def test_init(self, analyzer):
        """Test initialisation"""
        assert analyzer is not None
    
    def test_get_basic_stats(self, analyzer):
        """Test stats de base"""
        stats = analyzer.get_basic_stats()
        
        assert "nb_clients" in stats
        assert stats["nb_clients"] == 5
        assert "age" in stats
        assert "revenu" in stats
    
    def test_get_distribution_by_sexe(self, analyzer):
        """Test distribution par sexe"""
        dist = analyzer.get_distribution_by_sexe()
        
        assert len(dist) > 0
        assert sum(dist.values()) == 5
    
    def test_get_distribution_by_region(self, analyzer):
        """Test distribution par région"""
        dist = analyzer.get_distribution_by_region()
        
        assert len(dist) > 0
    
    def test_get_distribution_by_age_group(self, analyzer):
        """Test distribution par tranche d'âge"""
        dist = analyzer.get_distribution_by_age_group()
        
        assert len(dist) > 0
        assert sum(dist.values()) == 5
    
    def test_get_crosstab_sexe_region(self, analyzer):
        """Test tableau croisé"""
        crosstab = analyzer.get_crosstab_sexe_region()
        
        assert not crosstab.empty
    
    def test_get_average_revenu_by_region(self, analyzer):
        """Test revenu moyen par région"""
        result = analyzer.get_average_revenu_by_region()
        
        assert len(result) > 0
        assert all(isinstance(v, (int, float)) for v in result.values())
    
    def test_get_clients_dataframe(self, analyzer):
        """Test conversion DataFrame"""
        df = analyzer.get_clients_dataframe()
        
        assert len(df) == 5
        assert "age" in df.columns
        assert "revenu" in df.columns
    
    def test_get_summary_report(self, analyzer):
        """Test rapport récapitulatif"""
        report = analyzer.get_summary_report()
        
        assert "RAPPORT ANALYTIQUE" in report
        assert "Clients:" in report


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
