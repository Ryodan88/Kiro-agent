"""Modelo de participante de un proceso."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.process import Process


class ProcessParticipant(Base, TimestampMixin):
    """Persona o rol que participa en un proceso."""

    __tablename__ = "process_participants"

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int] = mapped_column(
        ForeignKey("processes.id"), index=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    role: Mapped[str | None] = mapped_column(String(150), nullable=True)

    process: Mapped[Process] = relationship(back_populates="participants")
