"""Modelo de Validation: registro generico de validaciones.

Usa una referencia generica (``entity_type`` + ``entity_id``) para poder
validar distintos tipos de entidad (proceso, conocimiento) sin acoplarse a una
sola. El campo ``validated_by`` guarda texto para, en el futuro, enlazarse a un
usuario real cuando se agregue autenticacion.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin


class Validation(Base, TimestampMixin):
    """Resultado de una validacion aplicada a una entidad del dominio."""

    __tablename__ = "validations"

    id: Mapped[int] = mapped_column(primary_key=True)
    entity_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    entity_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    validated_by: Mapped[str | None] = mapped_column(String(200), nullable=True)
    validated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    result: Mapped[str | None] = mapped_column(String(50), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
