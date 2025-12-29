"""
Tests unitaires pour ScoringModel
Exécuter avec: pytest tests/test_scoring.py -v
"""

import pytest
from src.services.scoring.scoring_model import ScoringModel
from src.services.scoring.explain import ScoreExplainer
from src.services.database.database_manager import DatabaseManager
from src.domain.models import Client, Transaction


@pytest.fixture
def temp_db(tmp_path):
    """Fixture: base de données temporaire"""
    db_path = tmp_path / "test.db"
    db = DatabaseManager(db_path)
    
    # Ajouter des clients de test
    clients_data = [
        ("Dupont", "Jean", 35, "M", 50000, "Île-de-France", 5),
        ("Martin", "Marie", 28, "F", 45000, "Bretagne", 3),
        ("Durand", "Pierre", 22, "M", 30000, "Occitanie", 1),
        ("Bernard", "Sophie", 50, "F", 70000, "Bretagne", 15),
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
        client_id = db.add_client(client)
        
        # Ajouter quelques transactions
        for i in range(max(0, anciennete - 2)):
            trans = Transaction(
                id_client=client_id,
                montant=100 + i * 50,
                type_op="Achat",
            )
            db.add_transaction(trans)
    
    yield db
    db.close()


@pytest.fixture
def scoring_model(temp_db):
    """Fixture: ScoringModel"""
    return ScoringModel(temp_db)


@pytest.fixture
def explainer(temp_db):
    """Fixture: ScoreExplainer"""
    return ScoreExplainer(temp_db)


class TestScoringModel:
    """Tests ScoringModel"""
    
    def test_init(self, scoring_model):
        """Test initialisation"""
        assert scoring_model is not None
        assert scoring_model.weights is not None
    
    def test_calculate_score(self, scoring_model, temp_db):
        """Test calcul de score"""
        client = temp_db.get_all_clients()[0]
        score, details = scoring_model.calculate_score(client)
        
        assert 0 <= score <= 100
        assert "age" in details
        assert "revenu" in details
    
    def test_get_risk_level(self, scoring_model):
        """Test classification en risque"""
        assert scoring_model.get_risk_level(80) == "BAS"
        assert scoring_model.get_risk_level(50) == "MOYEN"
        assert scoring_model.get_risk_level(20) == "ÉLEVÉ"
    
    def test_score_all_clients(self, scoring_model, temp_db):
        """Test scoring de tous les clients"""
        report = scoring_model.score_all_clients()
        
        assert report["nb_scored"] == 4
        assert report["nb_bas"] + report["nb_moyen"] + report["nb_eleve"] == 4
        assert len(temp_db.get_all_scores()) == 4
    
    def test_score_client(self, scoring_model):
        """Test scoring d'un client spécifique"""
        result = scoring_model.score_client(1)
        
        assert result is not None
        assert "score" in result
        assert "risque" in result
        assert 0 <= result["score"] <= 100


class TestScoreExplainer:
    """Tests ScoreExplainer"""
    
    def test_explain_score(self, explainer, scoring_model):
        """Test explication de score"""
        # D'abord scorer un client
        scoring_model.score_client(1)
        
        # Puis l'expliquer
        explanation = explainer.explain_score(1)
        
        assert "EXPLICATION DU SCORE" in explanation
        assert "SCORE FINAL" in explanation


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
