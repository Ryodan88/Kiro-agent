"""Modelo de ImprovementOpportunity: oportunidad de mejora de un proceso."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, enum_check
from app.models.enums import ImprovementPriority, ImprovementStatus

if TYPE_CHECKING:
    from app.models.process import Process


class ImprovementOpportunity(Base, TimestampMixin):
    """Oportunidad de mejora identificada durante el analisis del proceso."""

    __tablename__ = "improvement_opportunities"
    __table_args__ = (
        CheckConstraint(
            enum_check("priority", ImprovementPriority.values()),
            name="ck_improvements_priority",
        ),
        CheckConstraint(
            enum_check("status", ImprovementStatus.values()),
            name="ck_improvements_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"), index=True, nullable=False
    )

    problem_statement: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cause: Mapped[str | None] = mapped_column(Text, nullable=True)
    effect: Mapped[str | None] = mapped_column(Text, nullable=True)
    activity_id: Mapped[int | None] = mapped_column(
        ForeignKey("activities.id"), nullable=True
    )
    proposal: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_benefit: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str] = mapped_column(
        String(20), default=ImprovementPriority.MEDIA.value, nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(30), default=ImprovementStatus.IDENTIFICADO.value, index=True, nullable=False
    )
    observations: Mapped[str | None] = mapped_column(Text, nullable=True)

    process: Mapped[Process] = relationship(back_populates="improvements")
