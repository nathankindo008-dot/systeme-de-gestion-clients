"""
Performance Monitor - Suivi des performances
Détecte les goulots d'étranglement
"""

import time
from typing import Dict
from contextlib import contextmanager
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class PerformanceMonitor:
    """
    Moniteur de performance
    
    Responsabilités:
    - Mesurer le temps d'exécution
    - Enregistrer les métriques
    - Détecter les opérations lentes
    """
    
    def __init__(self):
        """Initialise le moniteur"""
        self.metrics: Dict[str, list] = {}
        self.slow_threshold = 1.0  # secondes
        logger.info("✓ PerformanceMonitor initialisé")
    
    @contextmanager
    def measure(self, operation_name: str):
        """
        Context manager pour mesurer le temps d'une opération
        
        Exemple:
            with monitor.measure("import_csv"):
                # opération
        """
        start_time = time.time()
        
        try:
            yield
        finally:
            duration = time.time() - start_time
            
            # Enregistrer
            if operation_name not in self.metrics:
                self.metrics[operation_name] = []
            self.metrics[operation_name].append(duration)
            
            # Alerter si lent
            if duration > self.slow_threshold:
                logger.warning(f"⚠️ Opération lente: {operation_name} ({duration:.2f}s)")
            else:
                logger.debug(f"✓ {operation_name}: {duration:.2f}s")
    
    def get_stats(self, operation_name: str) -> Dict[str, float]:
        """
        Retourne les statistiques d'une opération
        
        Returns:
            {min, max, avg, count}
        """
        if operation_name not in self.metrics:
            return {}
        
        times = self.metrics[operation_name]
        return {
            "min": min(times),
            "max": max(times),
            "avg": sum(times) / len(times),
            "count": len(times),
        }
    
    def report(self) -> str:
        """Retourne un rapport de performance"""
        report = "\n╔════════════════════════════════════════════════════════════════╗\n"
        report += "║              RAPPORT DE PERFORMANCE                           ║\n"
        report += "╚════════════════════════════════════════════════════════════════╝\n\n"
        
        for op_name in sorted(self.metrics.keys()):
            stats = self.get_stats(op_name)
            report += f"{op_name}:\n"
            report += f"  • Min: {stats['min']:.3f}s\n"
            report += f"  • Max: {stats['max']:.3f}s\n"
            report += f"  • Moy: {stats['avg']:.3f}s\n"
            report += f"  • Nb:  {stats['count']}\n\n"
        
        return report


# Moniteur global
_global_monitor = PerformanceMonitor()


def get_monitor() -> PerformanceMonitor:
    """Retourne le moniteur global"""
    return _global_monitor
