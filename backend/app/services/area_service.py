"""Logica de negocio para Areas organizacionales."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError
from app.models.area import Area
from app.schemas.area import AreaCreate, AreaUpdate


def list_areas(db: Session) -> list[Area]:
    """Devuelve todas las areas ordenadas por nombre."""
    return list(db.scalars(select(Area).order_by(Area.name)))


def get_area(db: Session, area_id: int) -> Area:
    """Obtiene un area por id o lanza NotFoundError."""
    area = db.get(Area, area_id)
    if area is None:
        raise NotFoundError(f"No existe el area con id {area_id}")
    return area


def create_area(db: Session, data: AreaCreate) -> Area:
    """Crea un area validando que el nombre no este repetido."""
    _ensure_name_unique(db, data.name)
    area = Area(name=data.name, description=data.description)
    db.add(area)
    db.commit()
    db.refresh(area)
    return area


def update_area(db: Session, area_id: int, data: AreaUpdate) -> Area:
    """Actualiza los campos enviados de un area."""
    area = get_area(db, area_id)
    changes = data.model_dump(exclude_unset=True)
    if "name" in changes and changes["name"] != area.name:
        _ensure_name_unique(db, changes["name"])
    for field, value in changes.items():
        setattr(area, field, value)
    db.commit()
    db.refresh(area)
    return area


def delete_area(db: Session, area_id: int) -> None:
    """Elimina un area. Falla si tiene procesos asociados."""
    area = get_area(db, area_id)
    if area.processes:
        raise ConflictError(
            "No se puede eliminar un area que tiene procesos asociados."
        )
    db.delete(area)
    db.commit()


def _ensure_name_unique(db: Session, name: str) -> None:
    existing = db.scalar(select(Area).where(Area.name == name))
    if existing is not None:
        raise ConflictError(f"Ya existe un area con el nombre '{name}'.")
