"""Exportación del reporte a CSV (botón de descarga de "Admin/Reportes").

El CSV se abre directamente en Excel o Google Sheets para hacer cálculos y gráficos
propios. Para imprimir o adjuntar el informe tal cual está el PDF (``pdf.py``).
"""

import csv
import io

from app.contexts.reports.domain.model import PeriodReport


def _value(number: float | None) -> str:
    """Celda de un indicador: vacía si no hay dato (en lugar de un 0 engañoso)."""
    return "" if number is None else str(number)


def report_to_csv(report: PeriodReport) -> str:
    """Arma el CSV: primero los indicadores del periodo y luego los viajes de cada día."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["indicador", "valor"])
    writer.writerow(["desde", report.first_day.isoformat()])
    writer.writerow(["hasta", report.last_day.isoformat()])
    writer.writerow(["viajes", report.total_trips])
    writer.writerow(["tendencia_pct", _value(report.trend_pct)])
    writer.writerow(["puntualidad_pct", _value(report.punctuality_pct)])
    writer.writerow(["satisfaccion", _value(report.satisfaction)])
    writer.writerow(["calificaciones", report.ratings_count])
    writer.writerow(["pasajeros", report.passengers])
    writer.writerow([])
    writer.writerow(["dia", "viajes"])
    for daily in report.trips_per_day:
        writer.writerow([daily.day.isoformat(), daily.trips])
    return buffer.getvalue()
