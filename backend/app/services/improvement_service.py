"""Logica de negocio para Oportunidades de mejora."""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.improvement import ImprovementOpportunity
from app.schemas.improvement import ImprovementCreate, ImprovementUpdate
from app.services import process_service


@dataclass
class ImprovementFilters:
    category: str | None = None  # no aplica directamente; se deja por compatibilidad
    priority: str | None = None
    status: str | None = None


def list_improvements(
    db: Session, process_id: int, filters: ImprovementFilters | None = None
) -> list[ImprovementOpportunity]:
    process_service.get_process(db, process_id)
    stmt = select(ImprovementOpportunity).where(
        ImprovementOpportunity.process_id == process_id
    )
    if filters:
        if filters.priority:
            stmt = stmt.where(ImprovementOpportunity.priority == filters.priority)
        if filters.status:
            stmt = stmt.where(ImprovementOpportunity.status == filters.status)
    return list(db.scalars(stmt.order_by(ImprovementOpportunity.id)))


def get_improvement(db: Session, improvement_id: int) -> ImprovementOpportunity:
    item = db.get(ImprovementOpportunity, improvement_id)
    if item is None:
        raise NotFoundError(f"No existe la oportunidad de mejora con id {improvement_id}")
    return item


def create_improvement(
    db: Session, process_id: int, data: ImprovementCreate
) -> ImprovementOpportunity:
    process_service.get_process(db, process_id)
    payload = data.model_dump()
    payload["priority"] = payload["priority"].value
    payload["status"] = payload["status"].value
    item = ImprovementOpportunity(process_id=process_id, **payload)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_improvement(
    db: Session, improvement_id: int, data: ImprovementUpdate
) -> ImprovementOpportunity:
    item = get_improvement(db, improvement_id)
    changes = data.model_dump(exclude_unset=True)
    if changes.get("priority") is not None:
        changes["priority"] = changes["priority"].value
    if changes.get("status") is not None:
        changes["status"] = changes["status"].value
    for field, value in changes.items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


def delete_improvement(db: Session, improvement_id: int) -> None:
    item = get_improvement(db, improvement_id)
    db.delete(item)
    db.commit()
