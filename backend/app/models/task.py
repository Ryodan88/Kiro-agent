"""Modelo de Task: tarea pendiente del panel diario.

A diferencia de las demas entidades, una tarea no pertenece a un proceso:
es una nota de trabajo del usuario (su "Mi dia"). Puede, opcionalmente,
quedar vinculada a un proceso para dar contexto.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, enum_check
from app.models.enums import TaskPriority, TaskStatus

if TYPE_CHECKING:
    from app.models.process import Process


class Task(Base, TimestampMixin):
    """Tarea pendiente del usuario, con prioridad, estado y fecha opcional."""

    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(
            enum_check("priority", TaskPriority.values()),
            name="ck_tasks_priority",
        ),
        CheckConstraint(
            enum_check("status", TaskStatus.values()),
            name="ck_tasks_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    priority: Mapped[str] = mapped_column(
        String(20), default=TaskPriority.MEDIA.value, nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20), default=TaskStatus.PENDIENTE.value, index=True, nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True, default=None)

    # Vinculo opcional a un proceso, para dar contexto a la tarea.
    process_id: Mapped[int | None] = mapped_column(
        ForeignKey("processes.id"), nullable=True, index=True
    )
    process: Mapped[Process | None] = relationship()
