"""Modelo de Document: documento o fuente relacionada con un proceso."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin

if TYPE_CHECKING:
    from app.models.process import Process


class Document(Base, TimestampMixin):
    """Documento o fuente de respaldo (ruta, URL o descripcion)."""

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int | None] = mapped_column(
        ForeignKey("processes.id"), index=True, nullable=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    source_ref: Mapped[str | None] = mapped_column(String(500), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    process: Mapped[Process | None] = relationship(back_populates="documents")
