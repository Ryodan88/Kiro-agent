"""Logica de negocio para Tareas del panel diario."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.models.enums import TaskStatus
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


@dataclass
class TaskFilters:
    status: str | None = None
    priority: str | None = None


def list_tasks(db: Session, filters: TaskFilters | None = None) -> list[Task]:
    stmt = select(Task)
    if filters:
        if filters.status:
            stmt = stmt.where(Task.status == filters.status)
        if filters.priority:
            stmt = stmt.where(Task.priority == filters.priority)
    # Pendientes primero; dentro de cada grupo, por fecha de vencimiento.
    stmt = stmt.order_by(Task.status, Task.due_date.is_(None), Task.due_date, Task.id.desc())
    return list(db.scalars(stmt))


def get_task(db: Session, task_id: int) -> Task:
    item = db.get(Task, task_id)
    if item is None:
        raise NotFoundError(f"No existe la tarea con id {task_id}")
    return item


def create_task(db: Session, data: TaskCreate) -> Task:
    payload = data.model_dump()
    payload["priority"] = payload["priority"].value
    payload["status"] = payload["status"].value
    item = Task(**payload)
    _sync_completed_at(item)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_task(db: Session, task_id: int, data: TaskUpdate) -> Task:
    item = get_task(db, task_id)
    changes = data.model_dump(exclude_unset=True)
    if changes.get("priority") is not None:
        changes["priority"] = changes["priority"].value
    if changes.get("status") is not None:
        changes["status"] = changes["status"].value
    for field, value in changes.items():
        setattr(item, field, value)
    _sync_completed_at(item)
    db.commit()
    db.refresh(item)
    return item


def delete_task(db: Session, task_id: int) -> None:
    item = get_task(db, task_id)
    db.delete(item)
    db.commit()


def _sync_completed_at(item: Task) -> None:
    """Pone o quita la fecha de completado segun el estado actual."""
    if item.status == TaskStatus.COMPLETADA.value:
        if item.completed_at is None:
            item.completed_at = datetime.now(timezone.utc)
    else:
        item.completed_at = None
