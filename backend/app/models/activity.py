"""Modelo de Activity: actividad dentro de un proceso."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, enum_check
from app.models.enums import ActivityType

if TYPE_CHECKING:
    from app.models.decision import Decision
    from app.models.process import Process


class Activity(Base, TimestampMixin):
    """Actividad ejecutada dentro de un proceso, con su orden y atributos."""

    __tablename__ = "activities"
    __table_args__ = (
        CheckConstraint(enum_check("type", ActivityType.values()), name="ck_activities_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"), index=True, nullable=False
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    responsible_role: Mapped[str | None] = mapped_column(String(200), nullable=True)
    area: Mapped[str | None] = mapped_column(String(150), nullable=True)
    type: Mapped[str] = mapped_column(
        String(30), default=ActivityType.MANUAL.value, nullable=False
    )
    required_input: Mapped[str | None] = mapped_column(Text, nullable=True)
    generated_output: Mapped[str | None] = mapped_column(Text, nullable=True)
    system_used: Mapped[str | None] = mapped_column(String(200), nullable=True)
    estimated_time: Mapped[str | None] = mapped_column(String(100), nullable=True)
    observations: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relacion opcional con una decision (para actividades de tipo decision).
    decision_id: Mapped[int | None] = mapped_column(
        ForeignKey("decisions.id"), nullable=True
    )

    process: Mapped[Process] = relationship(back_populates="activities")
    decision: Mapped[Decision | None] = relationship(
        back_populates="activities", foreign_keys=[decision_id]
    )
