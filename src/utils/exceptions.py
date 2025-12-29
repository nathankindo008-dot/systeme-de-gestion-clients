"""
Exceptions personnalisées pour SIGASC
"""


class SIGASCException(Exception):
    """Exception de base pour SIGASC"""
    pass


class DatabaseException(SIGASCException):
    """Erreur base de données"""
    pass


class ImportException(SIGASCException):
    """Erreur lors de l'import de données"""
    pass


class CleaningException(SIGASCException):
    """Erreur lors du nettoyage de données"""
    pass


class ScoringException(SIGASCException):
    """Erreur lors du calcul de score"""
    pass


class ExportException(SIGASCException):
    """Erreur lors de l'export"""
    pass


class ValidationException(SIGASCException):
    """Erreur de validation de données"""
    pass


class AnomalyException(SIGASCException):
    """Erreur lors de la détection d'anomalies"""
    pass
