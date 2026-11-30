"""Logica de negocio para la base de conocimiento.

Incluye el CRUD con pasos ordenados, busqueda y filtros, y la regla de
publicacion: un contenido solo puede marcarse como publicable si esta validado,
sin pendiente de confirmacion y con los campos minimos completos.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError, ValidationError
from app.models.enums import KnowledgeStatus
from app.models.knowledge import KnowledgeEntry, KnowledgeStep
from app.models.validation import Validation
from app.schemas.knowledge import KnowledgeCreate, KnowledgeUpdate


@dataclass
class KnowledgeFilters:
    q: str | None = None
    category: str | None = None
    process_id: int | None = None
    status: str | None = None


def list_knowledge(db: Session, filters: KnowledgeFilters | None = None) -> list[KnowledgeEntry]:
    stmt = select(KnowledgeEntry)
    if filters:
        if filters.q:
            like = f"%{filters.q}%"
            stmt = stmt.where(
                or_(
                    KnowledgeEntry.title.ilike(like),
                    KnowledgeEntry.topic_question.ilike(like),
                    KnowledgeEntry.answer_explanation.ilike(like),
                )
            )
        if filters.category:
            stmt = stmt.where(KnowledgeEntry.category == filters.category)
        if filters.process_id is not None:
            stmt = stmt.where(KnowledgeEntry.process_id == filters.process_id)
        if filters.status:
            stmt = stmt.where(KnowledgeEntry.status == filters.status)
    return list(db.scalars(stmt.order_by(KnowledgeEntry.updated_at.desc())))


def get_knowledge(db: Session, entry_id: int) -> KnowledgeEntry:
    entry = db.get(KnowledgeEntry, entry_id)
    if entry is None:
        raise NotFoundError(f"No existe el contenido de conocimiento con id {entry_id}")
    return entry


def create_knowledge(db: Session, data: KnowledgeCreate) -> KnowledgeEntry:
    payload = data.model_dump()
    steps = payload.pop("steps", [])
    entry = KnowledgeEntry(status=KnowledgeStatus.BORRADOR.value, **payload)
    db.add(entry)
    db.flush()
    _replace_steps(db, entry, steps)
    db.commit()
    db.refresh(entry)
    return entry


def update_knowledge(db: Session, entry_id: int, data: KnowledgeUpdate) -> KnowledgeEntry:
    entry = get_knowledge(db, entry_id)
    changes = data.model_dump(exclude_unset=True)
    steps = changes.pop("steps", None)
    if changes.get("status") is not None:
        changes["status"] = changes["status"].value
    for field, value in changes.items():
        setattr(entry, field, value)
    if steps is not None:
        _replace_steps(db, entry, steps)
    db.commit()
    db.refresh(entry)
    return entry


def delete_knowledge(db: Session, entry_id: int) -> None:
    entry = get_knowledge(db, entry_id)
    db.delete(entry)
    db.commit()


def publish(db: Session, entry_id: int) -> KnowledgeEntry:
    """Marca un contenido como publicable si cumple las condiciones.

    Requiere estado validado, sin pendiente de confirmacion y con titulo,
    respuesta, responsable y fuente/documento presentes.
    """
    entry = get_knowledge(db, entry_id)
    missing = _publish_blockers(entry)
    if missing:
        raise ValidationError("No se puede publicar. " + " ".join(missing))

    entry.status = KnowledgeStatus.PUBLICABLE.value
    db.add(
        Validation(
            entity_type="knowledge",
            entity_id=entry.id,
            validated_at=datetime.now(UTC),
            result="publicable",
            notes="Marcado como publicable tras cumplir las condiciones de validacion.",
        )
    )
    db.commit()
    db.refresh(entry)
    return entry


def _publish_blockers(entry: KnowledgeEntry) -> list[str]:
    reasons: list[str] = []
    if entry.status != KnowledgeStatus.VALIDADO.value:
        reasons.append("El contenido debe estar en estado 'validado'.")
    if entry.pending_confirmation:
        reasons.append("El contenido esta marcado como pendiente de confirmacion.")
    if not (entry.answer_explanation or "").strip():
        reasons.append("Falta la respuesta o explicacion.")
    if not (entry.info_responsible or "").strip():
        reasons.append("Falta el responsable de la informacion.")
    if entry.document_id is None:
        reasons.append("Falta el documento o fuente de respaldo.")
    return reasons


def _replace_steps(db: Session, entry: KnowledgeEntry, steps: list[dict]) -> None:
    for existing in list(entry.steps):
        db.delete(existing)
    db.flush()
    for i, step in enumerate(steps, start=1):
        order = step.get("order_index") or i
        db.add(KnowledgeStep(knowledge_entry_id=entry.id, order_index=order, text=step["text"]))
