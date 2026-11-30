"""Endpoints REST para Actividades."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.activity import (
    ActivityCreate,
    ActivityRead,
    ActivityUpdate,
    ReorderRequest,
)
from app.services import activity_service

router = APIRouter(tags=["actividades"])


@router.get("/api/processes/{process_id}/activities", response_model=list[ActivityRead])
def list_activities(process_id: int, db: Session = Depends(get_db)):
    return activity_service.list_activities(db, process_id)


@router.post(
    "/api/processes/{process_id}/activities",
    response_model=ActivityRead,
    status_code=status.HTTP_201_CREATED,
)
def create_activity(process_id: int, data: ActivityCreate, db: Session = Depends(get_db)):
    return activity_service.create_activity(db, process_id, data)


@router.post(
    "/api/processes/{process_id}/activities/reorder", response_model=list[ActivityRead]
)
def reorder_activities(process_id: int, data: ReorderRequest, db: Session = Depends(get_db)):
    return activity_service.reorder(db, process_id, data.activity_ids)


@router.put("/api/activities/{activity_id}", response_model=ActivityRead)
def update_activity(activity_id: int, data: ActivityUpdate, db: Session = Depends(get_db)):
    return activity_service.update_activity(db, activity_id, data)


@router.delete("/api/activities/{activity_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_activity(activity_id: int, db: Session = Depends(get_db)):
    activity_service.delete_activity(db, activity_id)
