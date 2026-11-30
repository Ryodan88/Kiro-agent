"""Logica de negocio para Actividades de un proceso."""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError, ValidationError
from app.models.activity import Activity
from app.schemas.activity import ActivityCreate, ActivityUpdate
from app.services import process_service


def list_activities(db: Session, process_id: int) -> list[Activity]:
    process_service.get_process(db, process_id)  # valida que el proceso exista
    return list(
        db.scalars(
            select(Activity)
            .where(Activity.process_id == process_id)
            .order_by(Activity.order_index, Activity.id)
        )
    )


def get_activity(db: Session, activity_id: int) -> Activity:
    activity = db.get(Activity, activity_id)
    if activity is None:
        raise NotFoundError(f"No existe la actividad con id {activity_id}")
    return activity


def create_activity(db: Session, process_id: int, data: ActivityCreate) -> Activity:
    process_service.get_process(db, process_id)
    payload = data.model_dump()
    # Si no se indica orden, se agrega al final.
    if not payload.get("order_index"):
        max_order = db.scalar(
            select(func.coalesce(func.max(Activity.order_index), 0)).where(
                Activity.process_id == process_id
            )
        )
        payload["order_index"] = (max_order or 0) + 1
    payload["type"] = payload["type"].value
    activity = Activity(process_id=process_id, **payload)
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


def update_activity(db: Session, activity_id: int, data: ActivityUpdate) -> Activity:
    activity = get_activity(db, activity_id)
    changes = data.model_dump(exclude_unset=True)
    if "type" in changes and changes["type"] is not None:
        changes["type"] = changes["type"].value
    for field, value in changes.items():
        setattr(activity, field, value)
    db.commit()
    db.refresh(activity)
    return activity


def delete_activity(db: Session, activity_id: int) -> None:
    activity = get_activity(db, activity_id)
    db.delete(activity)
    db.commit()


def reorder(db: Session, process_id: int, activity_ids: list[int]) -> list[Activity]:
    """Reasigna el orden segun la secuencia de ids recibida."""
    activities = {a.id: a for a in list_activities(db, process_id)}
    if set(activity_ids) != set(activities.keys()):
        raise ValidationError(
            "La lista de orden debe contener exactamente las actividades del proceso."
        )
    for position, activity_id in enumerate(activity_ids, start=1):
        activities[activity_id].order_index = position
    db.commit()
    return list_activities(db, process_id)
