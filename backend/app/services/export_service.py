"""Exportaciones de datos: conocimiento y reportes de indicadores.

Genera archivos en memoria (bytes) para descargar desde la API:
- Conocimiento: JSON, CSV, Excel (OpenPyXL) y Markdown.
- Reportes: Excel y PDF (ReportLab).

Las exportaciones de conocimiento conservan el proceso relacionado, la fuente,
la fecha de actualizacion y el estado de validacion.
"""

from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass

from openpyxl import Workbook
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.models.knowledge import KnowledgeEntry


@dataclass
class ExportResult:
    content: bytes
    media_type: str
    filename: str


# --- Conocimiento ------------------------------------------------------------


def _knowledge_row(entry: KnowledgeEntry) -> dict:
    """Representacion plana de un contenido, con sus relaciones y metadatos."""
    return {
        "id": entry.id,
        "titulo": entry.title,
        "categoria": entry.category,
        "proceso_id": entry.process_id,
        "proceso": entry.process.name if entry.process else None,
        "pregunta": entry.topic_question,
        "respuesta": entry.answer_explanation,
        "pasos": [s.text for s in sorted(entry.steps, key=lambda s: s.order_index)],
        "responsable": entry.info_responsible,
        "fuente": entry.document.title if entry.document else None,
        "estado_validacion": entry.status,
        "pendiente_confirmacion": entry.pending_confirmation,
        "fecha_actualizacion": entry.updated_at.isoformat() if entry.updated_at else None,
    }


def export_knowledge(entries: list[KnowledgeEntry], fmt: str) -> ExportResult:
    rows = [_knowledge_row(e) for e in entries]
    fmt = fmt.lower()
    if fmt == "json":
        content = json.dumps(rows, ensure_ascii=False, indent=2).encode("utf-8")
        return ExportResult(content, "application/json", "conocimiento.json")
    if fmt == "csv":
        return ExportResult(_knowledge_csv(rows), "text/csv", "conocimiento.csv")
    if fmt in ("xlsx", "excel"):
        return ExportResult(
            _knowledge_xlsx(rows),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "conocimiento.xlsx",
        )
    if fmt in ("md", "markdown"):
        return ExportResult(_knowledge_md(rows), "text/markdown", "conocimiento.md")
    raise ValueError(f"Formato no soportado: {fmt}")


_FLAT_FIELDS = [
    "id",
    "titulo",
    "categoria",
    "proceso",
    "pregunta",
    "respuesta",
    "responsable",
    "fuente",
    "estado_validacion",
    "pendiente_confirmacion",
    "fecha_actualizacion",
]


def _knowledge_csv(rows: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=[*_FLAT_FIELDS, "pasos"])
    writer.writeheader()
    for row in rows:
        flat = {k: row.get(k) for k in _FLAT_FIELDS}
        flat["pasos"] = " | ".join(row.get("pasos", []))
        writer.writerow(flat)
    return buf.getvalue().encode("utf-8-sig")


def _knowledge_xlsx(rows: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Conocimiento"
    headers = [*_FLAT_FIELDS, "pasos"]
    ws.append(headers)
    for row in rows:
        ws.append([*(row.get(k) for k in _FLAT_FIELDS), " | ".join(row.get("pasos", []))])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _knowledge_md(rows: list[dict]) -> bytes:
    lines: list[str] = ["# Base de conocimiento", ""]
    for row in rows:
        lines.append(f"## {row['titulo']}")
        lines.append("")
        if row.get("proceso"):
            lines.append(f"- **Proceso:** {row['proceso']}")
        if row.get("categoria"):
            lines.append(f"- **Categoria:** {row['categoria']}")
        lines.append(f"- **Estado:** {row['estado_validacion']}")
        if row.get("fuente"):
            lines.append(f"- **Fuente:** {row['fuente']}")
        if row.get("fecha_actualizacion"):
            lines.append(f"- **Actualizado:** {row['fecha_actualizacion']}")
        lines.append("")
        if row.get("pregunta"):
            lines.append(f"**Pregunta:** {row['pregunta']}")
            lines.append("")
        if row.get("respuesta"):
            lines.append(f"**Respuesta:** {row['respuesta']}")
            lines.append("")
        if row.get("pasos"):
            lines.append("**Pasos:**")
            for i, step in enumerate(row["pasos"], start=1):
                lines.append(f"{i}. {step}")
            lines.append("")
        lines.append("---")
        lines.append("")
    return "\n".join(lines).encode("utf-8")


# --- Reportes de indicadores -------------------------------------------------


def export_report(metrics: dict, fmt: str) -> ExportResult:
    """Exporta el reporte de indicadores a Excel o PDF."""
    rows = _report_rows(metrics)
    fmt = fmt.lower()
    if fmt in ("xlsx", "excel"):
        return ExportResult(
            _report_xlsx(rows),
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            "reporte_indicadores.xlsx",
        )
    if fmt == "pdf":
        return ExportResult(_report_pdf(rows), "application/pdf", "reporte_indicadores.pdf")
    raise ValueError(f"Formato no soportado: {fmt}")


def _report_rows(metrics: dict) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = [
        ("Total de procesos", str(metrics.get("total_processes", 0))),
        ("Procesos documentados (%)", f"{metrics.get('pct_documented', 0)}%"),
        ("Procesos validados (%)", f"{metrics.get('pct_validated', 0)}%"),
        ("Oportunidades de mejora", str(metrics.get("improvements_total", 0))),
        ("Contenidos de conocimiento", str(metrics.get("knowledge_total", 0))),
        ("Contenidos validados (%)", f"{metrics.get('pct_knowledge_validated', 0)}%"),
        ("Informacion pendiente de completar", str(metrics.get("pending_info", 0))),
    ]
    for status, count in (metrics.get("by_status") or {}).items():
        rows.append((f"Procesos en estado '{status}'", str(count)))
    return rows


def _report_xlsx(rows: list[tuple[str, str]]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Indicadores"
    ws.append(["Indicador", "Valor"])
    for label, value in rows:
        ws.append([label, value])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _report_pdf(rows: list[tuple[str, str]]) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="Reporte de indicadores")
    styles = getSampleStyleSheet()
    data = [["Indicador", "Valor"], *[[label, value] for label, value in rows]]
    table = Table(data, colWidths=[320, 160])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    title = Paragraph("Reporte de indicadores - ProcessHub", styles["Title"])
    doc.build([title, Spacer(1, 8 * mm), table])
    return buf.getvalue()
