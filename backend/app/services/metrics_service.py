"""Indicadores del dashboard calculados desde datos reales.

En esta fase se cubren los indicadores del tablero principal. El reporte
completo con filtros y exportaciones se agrega en la Fase 5.
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.area import Area
from app.models.enums import ImprovementStatus, KnowledgeStatus, ProcessStatus
from app.models.improvement import ImprovementOpportunity
from app.models.knowledge import KnowledgeEntry
from app.models.process import Process


def _active_processes():
    return select(Process).where(Process.deleted_at.is_(None))


def dashboard_metrics(db: Session) -> dict:
    """Devuelve los indicadores del dashboard calculados desde la base."""
    active = _active_processes().subquery()

    total = db.scalar(select(func.count()).select_from(active)) or 0

    # Conteo por estado.
    by_status_rows = db.execute(
        select(Process.status, func.count())
        .where(Process.deleted_at.is_(None))
        .group_by(Process.status)
    ).all()
    by_status = {status: count for status, count in by_status_rows}

    def count_for(status: ProcessStatus) -> int:
        return by_status.get(status.value, 0)

    # Conteo por area (incluye "Sin area" para procesos sin area asignada).
    by_area_rows = db.execute(
        select(func.coalesce(Area.name, "Sin area"), func.count(Process.id))
        .select_from(Process)
        .outerjoin(Area, Process.area_id == Area.id)
        .where(Process.deleted_at.is_(None))
        .group_by(Area.name)
    ).all()
    by_area = [{"area": name, "count": count} for name, count in by_area_rows]

    # Oportunidades de mejora (todas y las identificadas).
    improvements_total = db.scalar(select(func.count()).select_from(ImprovementOpportunity)) or 0
    improvements_identified = (
        db.scalar(
            select(func.count()).where(
                ImprovementOpportunity.status == ImprovementStatus.IDENTIFICADO.value
            )
        )
        or 0
    )

    # Contenidos de conocimiento.
    knowledge_total = db.scalar(select(func.count()).select_from(KnowledgeEntry)) or 0
    knowledge_validated = (
        db.scalar(
            select(func.count()).where(
                KnowledgeEntry.status.in_(
                    [KnowledgeStatus.VALIDADO.value, KnowledgeStatus.PUBLICABLE.value]
                )
            )
        )
        or 0
    )

    # Procesos recientes (para "actividad reciente") y pendientes de validacion.
    recent = db.scalars(
        _active_processes().order_by(Process.updated_at.desc()).limit(5)
    ).all()
    pending_review = db.scalars(
        _active_processes().where(
            Process.status == ProcessStatus.PENDIENTE_VALIDACION.value
        )
    ).all()

    return {
        "total_processes": total,
        "by_status": {
            "borrador": count_for(ProcessStatus.BORRADOR),
            "en_levantamiento": count_for(ProcessStatus.EN_LEVANTAMIENTO),
            "documentado": count_for(ProcessStatus.DOCUMENTADO),
            "pendiente_validacion": count_for(ProcessStatus.PENDIENTE_VALIDACION),
            "validado": count_for(ProcessStatus.VALIDADO),
            "preparado_chatbot": count_for(ProcessStatus.PREPARADO_CHATBOT),
        },
        "by_area": by_area,
        "improvements_total": improvements_total,
        "improvements_identified": improvements_identified,
        "knowledge_total": knowledge_total,
        "knowledge_validated": knowledge_validated,
        "recent_processes": [
            {
                "id": p.id,
                "code": p.code,
                "name": p.name,
                "status": p.status,
                "updated_at": p.updated_at.isoformat() if p.updated_at else None,
            }
            for p in recent
        ],
        "pending_review": [
            {"id": p.id, "code": p.code, "name": p.name} for p in pending_review
        ],
    }
