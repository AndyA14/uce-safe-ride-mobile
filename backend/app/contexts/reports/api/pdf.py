"""Exportación del reporte a PDF (botón "Exportar PDF" de "Admin/Reportes").

El CSV sirve para hacer cálculos propios en Excel; el PDF es para imprimir o adjuntar el
informe tal cual: indicadores, gráfico de barras de viajes por día y la tabla diaria.

Usa fpdf2 (Python puro, sin dependencias del sistema) con la fuente Helvetica integrada,
que cubre las tildes, la ñ y los signos ¿ ¡ del español (Latin-1).
"""

from datetime import datetime

from fpdf import FPDF

from app.contexts.reports.domain.model import LOCAL_TZ, PeriodReport, ReportPeriod

# Colores de la marca (azul institucional) y grises del texto, en RGB.
BRAND = (0, 56, 147)
TEXT = (30, 41, 59)
MUTED = (100, 116, 139)
GRID = (226, 232, 240)
# Alto del gráfico de barras en milímetros.
CHART_HEIGHT = 50
# Nombre del periodo en el título.
_PERIOD_NAMES = {ReportPeriod.WEEK: "semanal", ReportPeriod.MONTH: "mensual"}


def _value(number: float | None, suffix: str = "") -> str:
    """Indicador como texto; "Sin datos" si no hay nada que medir (evita un 0 engañoso)."""
    return "Sin datos" if number is None else f"{number:g}{suffix}"


def _trend(trend: float | None) -> str:
    """Tendencia con signo: "+12 %" o "-3 %"."""
    return "Sin datos" if trend is None else f"{trend:+g} %"


def report_to_pdf(report: PeriodReport, generated_at: datetime) -> bytes:
    """Arma el PDF del reporte y devuelve sus bytes."""
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_title(f"Reporte {_PERIOD_NAMES[report.period]} UCE Safe Ride")
    pdf.add_page()

    # Encabezado.
    pdf.set_text_color(*BRAND)
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, f"Reporte {_PERIOD_NAMES[report.period]} · UCE Safe Ride", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(*MUTED)
    pdf.set_font("Helvetica", "", 10)
    local = generated_at.astimezone(LOCAL_TZ).strftime("%d/%m/%Y %H:%M")
    period = f"Del {report.first_day:%d/%m/%Y} al {report.last_day:%d/%m/%Y} · generado el {local}"
    pdf.cell(0, 6, period, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # Indicadores en una tabla de dos columnas.
    rows = [
        ("Viajes realizados", str(report.total_trips)),
        ("Tendencia frente al periodo anterior", _trend(report.trend_pct)),
        ("Puntualidad (salida con 5 min de tolerancia)", _value(report.punctuality_pct, " %")),
        ("Satisfacción promedio", _value(report.satisfaction, " / 5")),
        ("Calificaciones recibidas", str(report.ratings_count)),
        ("Pasajeros transportados", str(report.passengers)),
    ]
    _section(pdf, "Indicadores")
    pdf.set_font("Helvetica", "", 11)
    for label, value in rows:
        pdf.set_text_color(*TEXT)
        pdf.cell(120, 8, label, border="B")
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, value, border="B", align="R", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 11)
    pdf.ln(6)

    _section(pdf, "Viajes por día")
    _bar_chart(pdf, report)
    pdf.ln(4)

    # Tabla diaria.
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(*MUTED)
    pdf.cell(60, 7, "Día", border="B")
    pdf.cell(0, 7, "Viajes", border="B", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*TEXT)
    for daily in report.trips_per_day:
        pdf.cell(60, 6, f"{daily.day:%d/%m/%Y}")
        pdf.cell(0, 6, str(daily.trips), align="R", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def _section(pdf: FPDF, title: str) -> None:
    """Título de una sección."""
    pdf.set_text_color(*BRAND)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")


def _bar_chart(pdf: FPDF, report: PeriodReport) -> None:
    """Gráfico de barras dibujado con rectángulos (una barra por día)."""
    days = report.trips_per_day
    width = pdf.w - pdf.l_margin - pdf.r_margin
    top = pdf.get_y()
    peak = max((d.trips for d in days), default=0) or 1
    slot = width / max(len(days), 1)
    bar = slot * 0.6
    # Línea base del gráfico.
    pdf.set_draw_color(*GRID)
    pdf.line(pdf.l_margin, top + CHART_HEIGHT, pdf.l_margin + width, top + CHART_HEIGHT)
    pdf.set_fill_color(*BRAND)
    pdf.set_font("Helvetica", "", 7)
    pdf.set_text_color(*MUTED)
    for index, daily in enumerate(days):
        height = CHART_HEIGHT * daily.trips / peak
        x = pdf.l_margin + index * slot + (slot - bar) / 2
        if height:
            pdf.rect(x, top + CHART_HEIGHT - height, bar, height, style="F")
        # Etiqueta del día debajo de la barra (en el mes, solo cada 5 días para que quepa).
        if len(days) <= 7 or index % 5 == 0:
            pdf.set_xy(x - 3, top + CHART_HEIGHT + 1)
            pdf.cell(bar + 6, 4, f"{daily.day:%d/%m}", align="C")
    pdf.set_xy(pdf.l_margin, top + CHART_HEIGHT + 6)
