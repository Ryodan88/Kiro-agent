"""Versionado de procesos: guarda instantaneas del estado de un proceso."""

from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.models.process import Process
from app.models.version import ProcessVersion

# Campos de la ficha incluidos en la instantanea de version.
_SNAPSHOT_FIELDS = (
    "code",
    "name",
    "area_id",
    "category",
    "description",
    "objective",
    "main_responsible",
    "frequency",
    "status",
    "trigger_event",
    "prerequisites",
    "required_inputs",
    "systems",
    "expected_result",
    "target_user_area",
    "observations",
)


def _snapshot_dict(process: Process) -> dict:
    return {field: getattr(process, field) for field in _SNAPSHOT_FIELDS}


def create_version(
    db: Session,
    process: Process,
    *,
    change_summary: str | None = None,
    previous_status: str | None = None,
    new_status: str | None = None,
    observations: str | None = None,
) -> ProcessVersion:
    """Crea una nueva version del proceso e incrementa su numero de version.

    Agrega el registro a la sesion; el commit lo hace el servicio que coordina.
    """
    next_number = process.current_version + 1
    version = ProcessVersion(
        process_id=process.id,
        version_number=next_number,
        snapshot=json.dumps(_snapshot_dict(process), ensure_ascii=False, default=str),
        change_summary=change_summary,
        previous_status=previous_status,
        new_status=new_status,
        observations=observations,
    )
    process.current_version = next_number
    db.add(version)
    return version
