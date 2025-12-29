"""
DatabaseManager - Gestion SQLite pour SIGASC
Initialisation, CRUD, requêtes filtrées, transactions
"""

import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime

from src.utils.logger import setup_logger
from src.utils.exceptions import DatabaseException
from src.domain.models import Client, Transaction, ScoreRecord
from src import config

logger = setup_logger(__name__)


class DatabaseManager:
    """
    Gestionnaire SQLite pour SIGASC
    
    Responsabilités:
    - Connexion et initialisation de la base
    - Création automatique des tables
    - CRUD sur clients, transactions, scores
    - Requêtes filtrées
    - Gestion des transactions SQL
    """
    
    def __init__(self, db_path: Path = config.DB_PATH):
        """
        Initialise le DatabaseManager
        
        Args:
            db_path: Chemin vers la base de données SQLite
        """
        self.db_path = db_path
        self.timeout = config.DB_TIMEOUT
        
        try:
            self.connection = None
            self._connect()
            self._create_tables()
            logger.info(f"✓ DatabaseManager initialisé: {self.db_path}")
        except Exception as e:
            logger.error(f"❌ Erreur initialisation DatabaseManager: {e}")
            raise DatabaseException(f"Impossible d'initialiser la base de données: {e}")
    
    def _connect(self) -> None:
        """Établit la connexion SQLite"""
        try:
            self.connection = sqlite3.connect(
                str(self.db_path),
                timeout=self.timeout,
                check_same_thread=False
            )
            self.connection.row_factory = sqlite3.Row  # Accès par colonne
            logger.debug(f"Connexion SQLite établie: {self.db_path}")
        except sqlite3.Error as e:
            raise DatabaseException(f"Impossible de se connecter à la base: {e}")
    
    def close(self) -> None:
        """Ferme la connexion SQLite"""
        if self.connection:
            self.connection.close()
            logger.info("Connexion SQLite fermée")
    
    def _execute(self, query: str, params: Tuple = ()) -> sqlite3.Cursor:
        """
        Exécute une requête SQL
        
        Args:
            query: Requête SQL
            params: Paramètres à lier
        
        Returns:
            sqlite3.Cursor
        
        Raises:
            DatabaseException si erreur
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            return cursor
        except sqlite3.Error as e:
            raise DatabaseException(f"Erreur SQL: {e}\nRequête: {query}")
    
    def _execute_commit(self, query: str, params: Tuple = ()) -> sqlite3.Cursor:
        """Exécute et valide la transaction"""
        try:
            cursor = self._execute(query, params)
            self.connection.commit()
            return cursor
        except DatabaseException:
            self.connection.rollback()
            raise
    
    def _create_tables(self) -> None:
        """Crée les tables si elles n'existent pas"""
        
        # Table CLIENTS
        create_clients = """
        CREATE TABLE IF NOT EXISTS clients (
            id_client INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            age INTEGER CHECK(age >= 0 AND age <= 150),
            sexe TEXT CHECK(sexe IN ('M', 'F', 'Autre')),
            revenu REAL CHECK(revenu >= 0),
            region TEXT NOT NULL,
            anciennete INTEGER CHECK(anciennete >= 0),
            score_initial REAL DEFAULT 0.0,
            date_creation TEXT NOT NULL,
            UNIQUE(nom, prenom, date_creation)
        )
        """
        
        # Table TRANSACTIONS
        create_transactions = """
        CREATE TABLE IF NOT EXISTS transactions (
            id_operation INTEGER PRIMARY KEY AUTOINCREMENT,
            id_client INTEGER NOT NULL,
            montant REAL NOT NULL CHECK(montant >= 0),
            type_op TEXT NOT NULL,
            date_op TEXT NOT NULL,
            FOREIGN KEY(id_client) REFERENCES clients(id_client) ON DELETE CASCADE
        )
        """
        
        # Table SCORING
        create_scoring = """
        CREATE TABLE IF NOT EXISTS scoring (
            id_score INTEGER PRIMARY KEY AUTOINCREMENT,
            id_client INTEGER NOT NULL UNIQUE,
            score_final REAL NOT NULL CHECK(score_final >= 0 AND score_final <= 100),
            niveau_risque TEXT CHECK(niveau_risque IN ('BAS', 'MOYEN', 'ÉLEVÉ')),
            date_score TEXT NOT NULL,
            FOREIGN KEY(id_client) REFERENCES clients(id_client) ON DELETE CASCADE
        )
        """
        
        try:
            self._execute(create_clients)
            self._execute(create_transactions)
            self._execute(create_scoring)
            self.connection.commit()
            
            # Créer les index pour optimiser les requêtes
            self._execute("CREATE INDEX IF NOT EXISTS idx_clients_region ON clients(region)")
            self._execute("CREATE INDEX IF NOT EXISTS idx_clients_age ON clients(age)")
            self._execute("CREATE INDEX IF NOT EXISTS idx_transactions_id_client ON transactions(id_client)")
            self._execute("CREATE INDEX IF NOT EXISTS idx_scoring_id_client ON scoring(id_client)")
            self.connection.commit()
            
            logger.info("✓ Tables créées/vérifiées avec succès")
        except DatabaseException as e:
            logger.error(f"❌ Erreur création tables: {e}")
            raise
    
    # ============================================================================
    # CRUD - CLIENTS
    # ============================================================================
    
    def add_client(self, client: Client) -> int:
        """
        Ajoute un client à la base
        
        Args:
            client: Objet Client
        
        Returns:
            id_client (inserted id)
        
        Raises:
            DatabaseException
        """
        try:
            cursor = self._execute_commit(
                """
                INSERT INTO clients 
                (nom, prenom, age, sexe, revenu, region, anciennete, score_initial, date_creation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    client.nom,
                    client.prenom,
                    client.age,
                    client.sexe,
                    client.revenu,
                    client.region,
                    client.anciennete,
                    client.score_initial,
                    client.date_creation,
                )
            )
            client_id = cursor.lastrowid
            logger.info(f"✓ Client ajouté: {client.nom_complet()} (id={client_id})")
            return client_id
        except DatabaseException as e:
            logger.error(f"❌ Erreur ajout client: {e}")
            raise
    
    def get_client(self, id_client: int) -> Optional[Client]:
        """
        Récupère un client par ID
        
        Args:
            id_client: ID du client
        
        Returns:
            Objet Client ou None
        """
        try:
            cursor = self._execute("SELECT * FROM clients WHERE id_client = ?", (id_client,))
            row = cursor.fetchone()
            if row:
                return self._row_to_client(row)
            return None
        except DatabaseException as e:
            logger.error(f"❌ Erreur récupération client: {e}")
            raise
    
    def get_all_clients(self) -> List[Client]:
        """Retourne tous les clients"""
        try:
            cursor = self._execute("SELECT * FROM clients")
            return [self._row_to_client(row) for row in cursor.fetchall()]
        except DatabaseException as e:
            logger.error(f"❌ Erreur récupération clients: {e}")
            raise
    
    def update_client(self, client: Client) -> bool:
        """
        Met à jour un client
        
        Args:
            client: Objet Client avec id_client
        
        Returns:
            True si mis à jour, False sinon
        """
        try:
            cursor = self._execute_commit(
                """
                UPDATE clients
                SET nom = ?, prenom = ?, age = ?, sexe = ?, revenu = ?, 
                    region = ?, anciennete = ?, score_initial = ?
                WHERE id_client = ?
                """,
                (
                    client.nom,
                    client.prenom,
                    client.age,
                    client.sexe,
                    client.revenu,
                    client.region,
                    client.anciennete,
                    client.score_initial,
                    client.id_client,
                )
            )
            if cursor.rowcount > 0:
                logger.info(f"✓ Client mis à jour: id={client.id_client}")
                return True
            return False
        except DatabaseException as e:
            logger.error(f"❌ Erreur mise à jour client: {e}")
            raise
    
    def delete_client(self, id_client: int) -> bool:
        """
        Supprime un client (cascade sur transactions et scoring)
        
        Args:
            id_client: ID du client
        
        Returns:
            True si supprimé, False sinon
        """
        try:
            cursor = self._execute_commit("DELETE FROM clients WHERE id_client = ?", (id_client,))
            if cursor.rowcount > 0:
                logger.info(f"✓ Client supprimé: id={id_client}")
                return True
            return False
        except DatabaseException as e:
            logger.error(f"❌ Erreur suppression client: {e}")
            raise
    
    def _row_to_client(self, row: sqlite3.Row) -> Client:
        """Convertit une ligne SQL en objet Client"""
        return Client(
            id_client=row["id_client"],
            nom=row["nom"],
            prenom=row["prenom"],
            age=row["age"],
            sexe=row["sexe"],
            revenu=row["revenu"],
            region=row["region"],
            anciennete=row["anciennete"],
            score_initial=row["score_initial"],
            date_creation=row["date_creation"],
        )
    
    # ============================================================================
    # REQUÊTES FILTRÉES - CLIENTS
    # ============================================================================
    
    def get_clients_by_region(self, region: str) -> List[Client]:
        """Retourne tous les clients d'une région"""
        try:
            cursor = self._execute(
                "SELECT * FROM clients WHERE region = ? ORDER BY nom",
                (region,)
            )
            return [self._row_to_client(row) for row in cursor.fetchall()]
        except DatabaseException as e:
            logger.error(f"❌ Erreur filtre région: {e}")
            raise
    
    def get_clients_by_age_range(self, min_age: int, max_age: int) -> List[Client]:
        """Retourne clients par tranche d'âge"""
        try:
            cursor = self._execute(
                "SELECT * FROM clients WHERE age BETWEEN ? AND ? ORDER BY age",
                (min_age, max_age)
            )
            return [self._row_to_client(row) for row in cursor.fetchall()]
        except DatabaseException as e:
            logger.error(f"❌ Erreur filtre âge: {e}")
            raise
    
    def get_clients_by_risk_level(self, niveau_risque: str) -> List[Client]:
        """Retourne clients par niveau de risque"""
        try:
            cursor = self._execute(
                """
                SELECT c.* FROM clients c
                JOIN scoring s ON c.id_client = s.id_client
                WHERE s.niveau_risque = ?
                ORDER BY s.score_final DESC
                """,
                (niveau_risque,)
            )
            return [self._row_to_client(row) for row in cursor.fetchall()]
        except DatabaseException as e:
            logger.error(f"❌ Erreur filtre risque: {e}")
            raise
    
    def search_clients(self, search_term: str) -> List[Client]:
        """Recherche clients par nom/prénom"""
        try:
            term = f"%{search_term}%"
            cursor = self._execute(
                "SELECT * FROM clients WHERE nom LIKE ? OR prenom LIKE ? ORDER BY nom",
                (term, term)
            )
            return [self._row_to_client(row) for row in cursor.fetchall()]
        except DatabaseException as e:
            logger.error(f"❌ Erreur recherche: {e}")
            raise
    
    # ============================================================================
    # CRUD - TRANSACTIONS
    # ============================================================================
    
    def add_transaction(self, transaction: Transaction) -> int:
        """Ajoute une transaction"""
        try:
            cursor = self._execute_commit(
                """
                INSERT INTO transactions (id_client, montant, type_op, date_op)
                VALUES (?, ?, ?, ?)
                """,
                (
                    transaction.id_client,
                    transaction.montant,
                    transaction.type_op,
                    transaction.date_op,
                )
            )
            return cursor.lastrowid
        except DatabaseException as e:
            logger.error(f"❌ Erreur ajout transaction: {e}")
            raise
    
    def get_transactions_by_client(self, id_client: int) -> List[Transaction]:
        """Retourne toutes les transactions d'un client"""
        try:
            cursor = self._execute(
                "SELECT * FROM transactions WHERE id_client = ? ORDER BY date_op DESC",
                (id_client,)
            )
            return [self._row_to_transaction(row) for row in cursor.fetchall()]
        except DatabaseException as e:
            logger.error(f"❌ Erreur récupération transactions: {e}")
            raise
    
    def _row_to_transaction(self, row: sqlite3.Row) -> Transaction:
        """Convertit une ligne SQL en objet Transaction"""
        return Transaction(
            id_operation=row["id_operation"],
            id_client=row["id_client"],
            montant=row["montant"],
            type_op=row["type_op"],
            date_op=row["date_op"],
        )
    
    # ============================================================================
    # CRUD - SCORING
    # ============================================================================
    
    def add_score(self, score: ScoreRecord) -> int:
        """Ajoute ou met à jour un score (UPSERT)"""
        try:
            cursor = self._execute_commit(
                """
                INSERT INTO scoring (id_client, score_final, niveau_risque, date_score)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id_client) DO UPDATE SET
                    score_final = excluded.score_final,
                    niveau_risque = excluded.niveau_risque,
                    date_score = excluded.date_score
                """,
                (
                    score.id_client,
                    score.score_final,
                    score.niveau_risque,
                    score.date_score,
                )
            )
            return cursor.lastrowid
        except DatabaseException as e:
            logger.error(f"❌ Erreur ajout score: {e}")
            raise
    
    def get_score(self, id_client: int) -> Optional[ScoreRecord]:
        """Récupère le score d'un client"""
        try:
            cursor = self._execute(
                "SELECT * FROM scoring WHERE id_client = ?",
                (id_client,)
            )
            row = cursor.fetchone()
            if row:
                return self._row_to_score(row)
            return None
        except DatabaseException as e:
            logger.error(f"❌ Erreur récupération score: {e}")
            raise
    
    def get_all_scores(self) -> List[ScoreRecord]:
        """Retourne tous les scores"""
        try:
            cursor = self._execute("SELECT * FROM scoring ORDER BY score_final DESC")
            return [self._row_to_score(row) for row in cursor.fetchall()]
        except DatabaseException as e:
            logger.error(f"❌ Erreur récupération scores: {e}")
            raise
    
    def _row_to_score(self, row: sqlite3.Row) -> ScoreRecord:
        """Convertit une ligne SQL en objet ScoreRecord"""
        return ScoreRecord(
            id_client=row["id_client"],
            score_final=row["score_final"],
            niveau_risque=row["niveau_risque"],
            date_score=row["date_score"],
        )
    
    # ============================================================================
    # STATISTIQUES GLOBALES
    # ============================================================================
    
    def get_stats(self) -> Dict[str, Any]:
        """Retourne des statistiques globales"""
        try:
            cursor = self._execute("SELECT COUNT(*) as total FROM clients")
            nb_clients = cursor.fetchone()[0]
            
            cursor = self._execute("SELECT COUNT(*) as total FROM transactions")
            nb_transactions = cursor.fetchone()[0]
            
            cursor = self._execute("SELECT COUNT(*) as total FROM scoring")
            nb_scores = cursor.fetchone()[0]
            
            return {
                "nb_clients": nb_clients,
                "nb_transactions": nb_transactions,
                "nb_scores": nb_scores,
                "timestamp": datetime.now().isoformat(),
            }
        except DatabaseException as e:
            logger.error(f"❌ Erreur récupération stats: {e}")
            raise
def update_client(self, client: Client) -> bool:
    """Met à jour un client"""
    try:
        session = self.Session()
        existing = session.query(ClientDB).filter(ClientDB.id_client == client.id_client).first()
        
        if not existing:
            return False
        
        existing.nom = client.nom
        existing.prenom = client.prenom
        existing.age = client.age
        existing.sexe = client.sexe
        existing.revenu = client.revenu
        existing.region = client.region
        existing.anciennete = client.anciennete
        existing.score_initial = client.score_initial
        
        session.commit()
        logger.info(f"✓ Client mis à jour: {client.nom_complet()}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur update client: {e}")
        return False
    finally:
        session.close()

def delete_client(self, client_id: int) -> bool:
    """Supprime un client (et ses transactions/scores associés)"""
    try:
        session = self.Session()
        
        # Supprimer les transactions
        session.query(TransactionDB).filter(TransactionDB.id_client == client_id).delete()
        
        # Supprimer les scores
        session.query(ScoreDB).filter(ScoreDB.id_client == client_id).delete()
        
        # Supprimer le client
        session.query(ClientDB).filter(ClientDB.id_client == client_id).delete()
        
        session.commit()
        logger.info(f"✓ Client supprimé: ID {client_id}")
        return True
    except Exception as e:
        logger.error(f"❌ Erreur suppression client: {e}")
        return False
    finally:
        session.close()
