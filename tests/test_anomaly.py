"""
Tests unitaires pour AnomalyDetector et Exporters
Exécuter avec: pytest tests/test_anomaly.py -v
"""

import pytest
from src.services.anomaly.anomaly_detector import AnomalyDetector
from src.services.export.excel_exporter import ExcelExporter
from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client, Transaction


@pytest.fixture
def temp_db(tmp_path):
    """Fixture: base de données temporaire"""
    db_path = tmp_path / "test.db"
    db = DatabaseManager(db_path)
    
    # Ajouter des clients
    clients_data = [
        ("Normal", "Client", 35, "M", 50000, "Île-de-France", 5),
        ("Suspect", "Âge", 150, "F", 45000, "Bretagne", 3),  # Âge suspect
        ("Inactif", "Client", 45, "M", 30000, "Occitanie", 10),  # Sans transactions
    ]
    
    for nom, prenom, age, sexe, revenu, region, anciennete in clients_data:
        client = Client(
            nom=nom,
            prenom=prenom,
            age=age,
            sexe=sexe,
            revenu=revenu,
            region=region,
            anciennete=anciennete,
        )
        db.add_client(client)
    
    yield db
    db.close()


@pytest.fixture
def detector(temp_db):
    """Fixture: AnomalyDetector"""
    return AnomalyDetector(temp_db)


@pytest.fixture
def excel_exporter(temp_db):
    """Fixture: ExcelExporter"""
    return ExcelExporter(temp_db)


class TestAnomalyDetector:
    """Tests AnomalyDetector"""
    
    def test_init(self, detector):
        """Test initialisation"""
        assert detector is not None
    
    def test_detect_statistical_anomalies(self, detector):
        """Test détection anomalies statistiques"""
        anomalies = detector.detect_statistical_anomalies()
        
        # Doit trouver l'âge suspect (150)
        assert len(anomalies) > 0
        assert any("ANOMALIE_ÂGE" in a['type'] for a in anomalies)
    
    def test_detect_behavioral_anomalies(self, detector):
        """Test détection anomalies comportementales"""
        anomalies = detector.detect_behavioral_anomalies()
        
        # Doit trouver l'inactivité
        assert any("INACTIVITÉ" in a['type'] for a in anomalies)
    
    def test_detect_all_anomalies(self, detector):
        """Test détection complète"""
        report = detector.detect_all_anomalies()
        
        assert "nb_total" in report
        assert "anomalies" in report
        assert report["nb_total"] > 0
    
    def test_get_anomaly_report(self, detector):
        """Test rapport d'anomalies"""
        detector.detect_all_anomalies()
        report = detector.get_anomaly_report()
        
        assert "RAPPORT D'ANOMALIES" in report


class TestExcelExporter:
    """Tests ExcelExporter"""
    
    def test_export_clients(self, excel_exporter, tmp_path):
        """Test export clients"""
        path = excel_exporter.export_clients(tmp_path / "test_clients.xlsx")
        
        assert path.exists()
        assert path.suffix == ".xlsx"
    
    def test_export_scores(self, excel_exporter, tmp_path):
        """Test export scores"""
        path = excel_exporter.export_scores(tmp_path / "test_scores.xlsx")
        
        assert path.exists()
        assert path.suffix == ".xlsx"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
