"""Endpoints REST para Areas."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.area import AreaCreate, AreaRead, AreaUpdate
from app.services import area_service

router = APIRouter(prefix="/api/areas", tags=["areas"])


@router.get("", response_model=list[AreaRead])
def list_areas(db: Session = Depends(get_db)):
    return area_service.list_areas(db)


@router.post("", response_model=AreaRead, status_code=status.HTTP_201_CREATED)
def create_area(data: AreaCreate, db: Session = Depends(get_db)):
    return area_service.create_area(db, data)


@router.get("/{area_id}", response_model=AreaRead)
def get_area(area_id: int, db: Session = Depends(get_db)):
    return area_service.get_area(db, area_id)


@router.put("/{area_id}", response_model=AreaRead)
def update_area(area_id: int, data: AreaUpdate, db: Session = Depends(get_db)):
    return area_service.update_area(db, area_id, data)


@router.delete("/{area_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_area(area_id: int, db: Session = Depends(get_db)):
    area_service.delete_area(db, area_id)
