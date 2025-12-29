"""
Système de logging centralisé pour SIGASC
Affiche en console ET écrit dans un fichier log.
"""

import logging
import logging.handlers
from pathlib import Path
from src import config


def setup_logger(name: str) -> logging.Logger:
    """
    Configure un logger pour un module donné.
    
    Args:
        name: Nom du logger (généralement __name__)
    
    Returns:
        logging.Logger configuré
    
    Exemple:
        >>> logger = setup_logger(__name__)
        >>> logger.info("Application démarrée")
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, config.LOG_LEVEL))
    
    # Éviter d'ajouter les handlers plusieurs fois
    if logger.hasHandlers():
        return logger
    
    # Format personnalisé
    formatter = logging.Formatter(
        fmt=config.LOG_FORMAT,
        datefmt=config.LOG_DATE_FORMAT
    )
    
    # Handler FICHIER
    file_handler = logging.FileHandler(config.LOG_FILE, encoding="utf-8")
    file_handler.setLevel(getattr(logging, config.LOG_LEVEL))
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    # Handler CONSOLE
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, config.LOG_LEVEL))
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger


# Logger par défaut (root)
root_logger = setup_logger("SIGASC")
