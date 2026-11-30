"""Registro de auditoria: deja constancia de los cambios del dominio."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from app.models.audit import AuditLog
from app.models.enums import AuditAction


def record(
    db: Session,
    *,
    entity_type: str,
    entity_id: int,
    action: AuditAction,
    changes: dict[str, Any] | None = None,
) -> None:
    """Agrega un registro de auditoria a la sesion (no hace commit).

    El commit lo realiza el servicio que orquesta la operacion, de modo que la
    auditoria y el cambio de datos queden en la misma transaccion.
    """
    db.add(
        AuditLog(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action.value,
            changes=json.dumps(changes, ensure_ascii=False, default=str) if changes else None,
        )
    )
