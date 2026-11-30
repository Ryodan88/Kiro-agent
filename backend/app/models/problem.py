"""Modelo de Problem: problema detectado en un proceso."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, enum_check
from app.models.enums import ProblemCategory

if TYPE_CHECKING:
    from app.models.process import Process


class Problem(Base, TimestampMixin):
    """Dificultad, error o ineficiencia detectada en un proceso."""

    __tablename__ = "problems"
    __table_args__ = (
        CheckConstraint(
            enum_check("category", ProblemCategory.values()), name="ck_problems_category"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"), index=True, nullable=False
    )
    category: Mapped[str] = mapped_column(
        String(40), default=ProblemCategory.OTROS.value, nullable=False
    )
    description: Mapped[str] = mapped_column(Text, nullable=False)
    # Actividad relacionada (opcional).
    activity_id: Mapped[int | None] = mapped_column(
        ForeignKey("activities.id"), nullable=True
    )

    process: Mapped[Process] = relationship(back_populates="problems")
