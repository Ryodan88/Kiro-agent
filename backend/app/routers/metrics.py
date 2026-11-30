"""Endpoints de indicadores."""

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services import export_service, metrics_service

router = APIRouter(prefix="/api/metrics", tags=["indicadores"])


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    return metrics_service.dashboard_metrics(db)


@router.get("/report")
def report(
    area_id: int | None = Query(default=None),
    category: str | None = Query(default=None),
    status: str | None = Query(default=None),
    responsible: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    return metrics_service.report_metrics(
        db, area_id=area_id, category=category, status=status, responsible=responsible
    )


@router.get("/report/export")
def report_export(
    fmt: str = Query(default="xlsx", alias="format"),
    area_id: int | None = Query(default=None),
    category: str | None = Query(default=None),
    status: str | None = Query(default=None),
    responsible: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    metrics = metrics_service.report_metrics(
        db, area_id=area_id, category=category, status=status, responsible=responsible
    )
    result = export_service.export_report(metrics, fmt)
    return Response(
        content=result.content,
        media_type=result.media_type,
        headers={"Content-Disposition": f'attachment; filename="{result.filename}"'},
    )
