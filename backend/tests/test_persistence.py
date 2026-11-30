"""Pruebas base de persistencia (Fase 1).

Verifican que el esquema permite crear entidades, que los datos persisten tras
reabrir una sesion y que el borrado logico (soft delete) oculta los registros.
"""

from datetime import UTC, datetime

from sqlalchemy import select

from app.models.area import Area
from app.models.enums import ProcessStatus
from app.models.process import Process


def test_crear_area_y_proceso(db_session):
    area = Area(name="Recursos Humanos", description="Area de RR.HH.")
    db_session.add(area)
    db_session.flush()

    proceso = Process(
        code="PRH-0001",
        name="Solicitud de vacaciones",
        area_id=area.id,
        status=ProcessStatus.BORRADOR.value,
    )
    db_session.add(proceso)
    db_session.commit()

    assert proceso.id is not None
    assert proceso.created_at is not None
    assert proceso.area.name == "Recursos Humanos"


def test_persistencia_tras_reconsulta(db_session):
    db_session.add(Process(code="PRH-0002", name="Onboarding"))
    db_session.commit()
    db_session.expunge_all()  # fuerza releer desde la base

    proceso = db_session.scalar(select(Process).where(Process.code == "PRH-0002"))
    assert proceso is not None
    assert proceso.name == "Onboarding"
    assert proceso.status == ProcessStatus.BORRADOR.value


def test_borrador_sin_campos_opcionales(db_session):
    # Solo el nombre es obligatorio para guardar un borrador.
    proceso = Process(code="PRH-0003", name="Proceso minimo")
    db_session.add(proceso)
    db_session.commit()

    assert proceso.id is not None
    assert proceso.objective is None
    assert proceso.area_id is None


def test_soft_delete_oculta_registro(db_session):
    proceso = Process(code="PRH-0004", name="Proceso a eliminar")
    db_session.add(proceso)
    db_session.commit()

    proceso.deleted_at = datetime.now(UTC)
    db_session.commit()

    activos = db_session.scalars(
        select(Process).where(Process.deleted_at.is_(None))
    ).all()
    assert all(p.code != "PRH-0004" for p in activos)
    assert proceso.is_deleted is True
