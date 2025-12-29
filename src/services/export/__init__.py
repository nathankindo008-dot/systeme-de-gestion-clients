"""Module services/export - Exportation en Excel/PDF

Importe `ExcelExporter` normalement. Pour `PDFExporter` nous essayons
un import optionnel afin d'éviter d'échouer si `reportlab` n'est pas
installé (utile pour des environnements de test légers).
"""
from src.services.export.excel_exporter import ExcelExporter

# Import optionnel de PDFExporter (reportlab peut manquer en CI/dev)
try:
	from src.services.export.pdf_exporter import PDFExporter  # type: ignore
except Exception:
	PDFExporter = None  # type: ignore

__all__ = ["ExcelExporter", "PDFExporter"]
