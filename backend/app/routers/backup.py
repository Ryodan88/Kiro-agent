"""Endpoints de respaldo y restauracion de la base de datos."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.services import backup_service

router = APIRouter(prefix="/api/backups", tags=["respaldos"])


class RestoreRequest(BaseModel):
    filename: str


@router.get("")
def list_backups():
    return backup_service.list_backups()


@router.post("")
def create_backup():
    return backup_service.create_backup()


@router.post("/restore")
def restore_backup(data: RestoreRequest):
    return backup_service.restore_backup(data.filename)
