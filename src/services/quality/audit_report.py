"""
audit_report.py - Génération de rapports simplifié
"""

from datetime import datetime
from pathlib import Path
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def generate_txt_report(audit_results, output_path=None):
    """Génère un rapport TXT"""
    report = f"""
╔════════════════════════════════════════════════════════════════════════════╗
║                        RAPPORT D'AUDIT COMPLET                            ║
║                         SIGASC - Qualité Données                          ║
╚════════════════════════════════════════════════════════════════════════════╝

Date: {audit_results['timestamp']}
Clients vérifiés: {audit_results['nb_clients_checked']}

Doublons: {len(audit_results['duplicates'])}
Outliers: {len(audit_results['outliers'])}
NA/Invalides: {len(audit_results['missing_values'])}
Erreurs logiques: {len(audit_results['logical_errors'])}

TOTAL ANOMALIES: {len(audit_results['duplicates']) + len(audit_results['outliers']) + len(audit_results['missing_values']) + len(audit_results['logical_errors'])}
"""
    
    if output_path:
        output_path.write_text(report, encoding="utf-8")
        logger.info(f"✓ Rapport TXT sauvegardé: {output_path}")
    
    return report


def generate_html_report(audit_results, output_path=None):
    """Génère un rapport HTML"""
    html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Rapport d'Audit SIGASC</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #0066cc; }}
        .summary {{ background: #e8f4f8; padding: 15px; border-radius: 5px; }}
    </style>
</head>
<body>
    <h1>📋 Rapport d'Audit SIGASC</h1>
    <div class="summary">
        <p><strong>Date:</strong> {audit_results['timestamp']}</p>
        <p><strong>Clients vérifiés:</strong> {audit_results['nb_clients_checked']}</p>
        <p><strong>Total anomalies:</strong> {len(audit_results['duplicates']) + len(audit_results['outliers']) + len(audit_results['missing_values']) + len(audit_results['logical_errors'])}</p>
    </div>
</body>
</html>
"""
    
    if output_path:
        output_path.write_text(html, encoding="utf-8")
        logger.info(f"✓ Rapport HTML sauvegardé: {output_path}")
    
    return html
