"""Modelo de Note: nota rápida del panel diario.

Como la tarea, una nota es del usuario (su "Mi día") y no pertenece a un
proceso, aunque puede vincularse a uno de forma opcional para dar contexto.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.process import Process


class Note(Base, TimestampMixin):
    """Nota rápida del usuario, con título opcional y contenido."""

    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str | None] = mapped_column(String(200), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Vínculo opcional a un proceso, para dar contexto a la nota.
    process_id: Mapped[int | None] = mapped_column(
        ForeignKey("processes.id"), nullable=True, index=True
    )
    process: Mapped[Process | None] = relationship()
