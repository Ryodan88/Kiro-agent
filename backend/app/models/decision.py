"""Modelos de Decision y sus resultados posibles."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.activity import Activity
    from app.models.process import Process


class Decision(Base, TimestampMixin):
    """Punto de decision dentro de un proceso."""

    __tablename__ = "decisions"

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"), index=True, nullable=False
    )
    question: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    process: Mapped[Process] = relationship(back_populates="decisions")
    outcomes: Mapped[list[DecisionOutcome]] = relationship(
        back_populates="decision", cascade="all, delete-orphan"
    )
    activities: Mapped[list[Activity]] = relationship(
        back_populates="decision", foreign_keys="Activity.decision_id"
    )


class DecisionOutcome(Base, TimestampMixin):
    """Resultado posible de una decision (ej. "Si" / "No")."""

    __tablename__ = "decision_outcomes"

    id: Mapped[int] = mapped_column(primary_key=True)
    decision_id: Mapped[int] = mapped_column(
        ForeignKey("decisions.id"), index=True, nullable=False
    )
    label: Mapped[str] = mapped_column(String(100), nullable=False)
    result_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Actividad a la que lleva este resultado (opcional).
    next_activity_id: Mapped[int | None] = mapped_column(
        ForeignKey("activities.id"), nullable=True
    )

    decision: Mapped[Decision] = relationship(back_populates="outcomes")
