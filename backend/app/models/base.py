"""Mixins reutilizables para los modelos ORM."""

from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import Mapped, mapped_column


def enum_check(column: str, values: list[str]) -> str:
    """Construye la expresion SQL de un CHECK que restringe ``column`` a ``values``.

    Ej: ``enum_check("status", ["a", "b"])`` -> ``status IN ('a', 'b')``.
    """
    joined = ", ".join(f"'{v}'" for v in values)
    return f"{column} IN ({joined})"


class TimestampMixin:
    """Agrega columnas de fecha de creacion y actualizacion automaticas."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class SoftDeleteMixin:
    """Agrega borrado logico mediante una marca de tiempo ``deleted_at``.

    Un registro con ``deleted_at`` no nulo se considera eliminado y debe
    quedar oculto en las consultas de la aplicacion.
    """

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None
