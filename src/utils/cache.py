"""
Cache Manager - Gestion du cache pour optimisations
Cache les résultats d'opérations coûteuses
"""

import time
from typing import Any, Callable, Dict, Optional
from functools import wraps
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class CacheManager:
    """
    Gestionnaire de cache simple
    
    Responsabilités:
    - Stocker les résultats en cache
    - Invalider le cache au besoin
    - Gérer la durée de vie du cache
    """
    
    def __init__(self, ttl_seconds: int = 300):
        """
        Initialise le cache
        
        Args:
            ttl_seconds: Durée de vie du cache en secondes (défaut 5 min)
        """
        self.cache: Dict[str, Any] = {}
        self.timestamps: Dict[str, float] = {}
        self.ttl = ttl_seconds
        logger.info(f"✓ CacheManager initialisé (TTL: {ttl_seconds}s)")
    
    def get(self, key: str) -> Optional[Any]:
        """
        Récupère une valeur du cache
        
        Args:
            key: Clé du cache
        
        Returns:
            Valeur en cache ou None si expiré/inexistant
        """
        if key not in self.cache:
            return None
        
        # Vérifier l'expiration
        age = time.time() - self.timestamps[key]
        if age > self.ttl:
            del self.cache[key]
            del self.timestamps[key]
            logger.debug(f"Cache expiré: {key}")
            return None
        
        logger.debug(f"Cache hit: {key}")
        return self.cache[key]
    
    def set(self, key: str, value: Any) -> None:
        """
        Stocke une valeur en cache
        
        Args:
            key: Clé du cache
            value: Valeur à stocker
        """
        self.cache[key] = value
        self.timestamps[key] = time.time()
        logger.debug(f"Cache set: {key}")
    
    def clear(self) -> None:
        """Vide complètement le cache"""
        self.cache.clear()
        self.timestamps.clear()
        logger.info("Cache vidé")
    
    def invalidate(self, key: str) -> None:
        """Invalide une clé spécifique"""
        if key in self.cache:
            del self.cache[key]
            del self.timestamps[key]
            logger.debug(f"Cache invalidé: {key}")


def cached(ttl: int = 300):
    """
    Décorateur pour mettre en cache les résultats de fonction
    
    Args:
        ttl: Durée de vie en secondes
    
    Exemple:
        @cached(ttl=300)
        def ma_fonction():
            # Résultat coûteux
            return result
    """
    cache_mgr = CacheManager(ttl)
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Créer une clé basée sur le nom et les args
            cache_key = f"{func.__name__}_{args}_{kwargs}"
            
            # Vérifier le cache
            cached_result = cache_mgr.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Calculer et mettre en cache
            result = func(*args, **kwargs)
            cache_mgr.set(cache_key, result)
            return result
        
        return wrapper
    
    return decorator


# Cache global
_global_cache = CacheManager(ttl_seconds=300)


def get_cache() -> CacheManager:
    """Retourne le cache global"""
    return _global_cache
