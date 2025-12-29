"""
Modèles métier pour SIGASC
Représentent clients, transactions et scores
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Client:
    """Modèle Client"""
    id_client: Optional[int] = None
    nom: str = ""
    prenom: str = ""
    age: int = 0
    sexe: str = "M"  # M, F, Autre
    revenu: float = 0.0
    region: str = "Île-de-France"
    anciennete: int = 0  # en années
    score_initial: float = 0.0
    date_creation: Optional[str] = None
    
    def __post_init__(self):
        """Validation basique post-création"""
        if self.date_creation is None:
            self.date_creation = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def nom_complet(self) -> str:
        """Retourne le nom complet du client"""
        return f"{self.prenom} {self.nom}".strip()
    
    def __repr__(self) -> str:
        return f"Client(id={self.id_client}, nom={self.nom_complet()}, age={self.age}, revenu={self.revenu})"


@dataclass
class Transaction:
    """Modèle Transaction"""
    id_operation: Optional[int] = None
    id_client: int = 0
    montant: float = 0.0
    type_op: str = "Achat"  # Achat, Paiement, Retrait, etc.
    date_op: Optional[str] = None
    
    def __post_init__(self):
        """Validation basique post-création"""
        if self.date_op is None:
            self.date_op = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def __repr__(self) -> str:
        return f"Transaction(id={self.id_operation}, client={self.id_client}, montant={self.montant}, type={self.type_op})"


@dataclass
class ScoreRecord:
    """Modèle ScoreRecord (résultat de scoring)"""
    id_client: int = 0
    score_final: float = 0.0
    niveau_risque: str = "MOYEN"  # BAS, MOYEN, ÉLEVÉ
    date_score: Optional[str] = None
    details: dict = field(default_factory=dict)  # ex: {age: 10, revenu: 25, ...}
    
    def __post_init__(self):
        """Validation basique post-création"""
        if self.date_score is None:
            self.date_score = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def __repr__(self) -> str:
        return f"ScoreRecord(client={self.id_client}, score={self.score_final}, risque={self.niveau_risque})"
