"""
PDFExporter - Exportation en PDF
Crée des rapports professionnels en PDF
"""

from datetime import datetime
from pathlib import Path
from typing import Optional

from src.utils.logger import setup_logger
from src.services.database.database_manager import DatabaseManager
from src.services.analytics.analyzer import Analyzer
from src.services.scoring.scoring_model import ScoringModel
from src.services.anomaly.anomaly_detector import AnomalyDetector
from src import config

logger = setup_logger(__name__)

# Vérifier si reportlab est disponible
try:
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    logger.warning("⚠️ reportlab non installé. PDF export désactivé.")
    REPORTLAB_AVAILABLE = False


class PDFExporter:
    """
    Exporteur PDF pour SIGASC
    
    Responsabilités:
    - Générer rapport PDF professionnel
    - Intégrer des graphiques
    - Formater les données
    """
    
    def __init__(self, db: DatabaseManager):
        """Initialise l'exporteur PDF"""
        self.db = db
        self.analyzer = Analyzer(db)
        self.scoring_model = ScoringModel(db)
        self.anomaly_detector = AnomalyDetector(db)
        
        if not REPORTLAB_AVAILABLE:
            logger.warning("⚠️ PDFExporter: reportlab non disponible")
        
        logger.info("✓ PDFExporter initialisé")
    
    def export_report(self, output_path: Optional[Path] = None) -> Path:
        """
        Exporte un rapport complet en PDF
        
        Args:
            output_path: Chemin de sauvegarde (optional)
        
        Returns:
            Chemin du fichier créé
        """
        try:
            if not REPORTLAB_AVAILABLE:
                raise ImportError("reportlab n'est pas installé. Exécutez: pip install reportlab")
            
            logger.info("📄 Génération du rapport PDF...")
            
            if output_path is None:
                output_path = config.EXPORTS_DIR / f"rapport_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Créer le document
            doc = SimpleDocTemplate(str(output_path), pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            # Titre
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1f4e78'),
                spaceAfter=30,
                alignment=1  # Center
            )
            elements.append(Paragraph("RAPPORT SIGASC", title_style))
            elements.append(Paragraph(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}", styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            # SECTION 1: Statistiques générales
            elements.append(Paragraph("1. Statistiques Générales", styles['Heading2']))
            
            stats = self.analyzer.get_basic_stats()
            stats_data = [
                ["Métrique", "Valeur"],
                ["Nombre de clients", str(stats.get('nb_clients', 0))],
                ["Âge moyen", f"{stats.get('age', {}).get('moyenne', 0):.1f}"],
                ["Revenu moyen", f"{stats.get('revenu', {}).get('moyenne', 0):,.0f}€"],
                ["Revenu total", f"{stats.get('revenu', {}).get('total', 0):,.0f}€"],
            ]
            
            stats_table = Table(stats_data, colWidths=[3*inch, 2*inch])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4e78')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(stats_table)
            elements.append(Spacer(1, 0.3*inch))
            
            # SECTION 2: Scoring
            elements.append(PageBreak())
            elements.append(Paragraph("2. Résultats du Scoring", styles['Heading2']))
            
            scores = self.db.get_all_scores()
            if scores:
                nb_bas = sum(1 for s in scores if s.niveau_risque == "BAS")
                nb_moyen = sum(1 for s in scores if s.niveau_risque == "MOYEN")
                nb_eleve = sum(1 for s in scores if s.niveau_risque == "ÉLEVÉ")
                
                scoring_data = [
                    ["Niveau de risque", "Nombre", "Pourcentage"],
                    ["BAS", str(nb_bas), f"{nb_bas/max(1, len(scores))*100:.1f}%"],
                    ["MOYEN", str(nb_moyen), f"{nb_moyen/max(1, len(scores))*100:.1f}%"],
                    ["ÉLEVÉ", str(nb_eleve), f"{nb_eleve/max(1, len(scores))*100:.1f}%"],
                ]
                
                scoring_table = Table(scoring_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
                scoring_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#51cf66')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                elements.append(scoring_table)
            else:
                elements.append(Paragraph("Aucun score disponible", styles['Normal']))
            
            elements.append(Spacer(1, 0.3*inch))
            
            # SECTION 3: Anomalies
            elements.append(PageBreak())
            elements.append(Paragraph("3. Anomalies Détectées", styles['Heading2']))
            
            anom_report = self.anomaly_detector.detect_all_anomalies()
            
            anom_info = f"""
Total anomalies: {anom_report['nb_total']}<br/>
Sévérité ÉLEVÉE: {anom_report['nb_eleves']}<br/>
Sévérité MOYENNE: {anom_report['nb_moyennes']}<br/>
Sévérité BASSE: {anom_report['nb_basses']}
"""
            elements.append(Paragraph(anom_info, styles['Normal']))
            
            # Tableau des top anomalies
            if anom_report['anomalies']:
                anom_data = [["ID", "Nom", "Type", "Sévérité"]]
                for anom in anom_report['anomalies'][:10]:
                    anom_data.append([
                        str(anom['id_client']),
                        anom['nom'][:20],
                        anom['type'][:15],
                        anom['severite']
                    ])
                
                anom_table = Table(anom_data, colWidths=[0.8*inch, 1.5*inch, 1.5*inch, 1.2*inch])
                anom_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ff6b6b')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                
                elements.append(anom_table)
            else:
                elements.append(Paragraph("Aucune anomalie détectée", styles['Normal']))
            
            # Build PDF
            doc.build(elements)
            
            logger.info(f"✓ Rapport PDF exporté: {output_path}")
            return output_path
        
        except ImportError as ie:
            logger.error(f"❌ reportlab manquant: {ie}")
            raise
        except Exception as e:
            logger.error(f"❌ Erreur export PDF: {e}")
            raise
