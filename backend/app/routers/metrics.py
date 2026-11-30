"""Endpoints de indicadores."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services import metrics_service

router = APIRouter(prefix="/api/metrics", tags=["indicadores"])


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return metrics_service.dashboard_metrics(db)
