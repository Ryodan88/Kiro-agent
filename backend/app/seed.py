"""Carga datos ficticios de demostracion.

Uso:
    python -m app.seed

Crea areas y procesos de RR.HH. de ejemplo (ficticios, sin datos personales
reales) para poder explorar la aplicacion. La version completa del seed
(actividades, decisiones, conocimiento) se amplia en la Fase 5.
"""

from __future__ import annotations

from app.core.database import SessionLocal
from app.models.area import Area
from app.models.enums import ProcessStatus
from app.models.process import Process

# Datos de demostracion. [DEMO] en las observaciones los marca claramente.
_AREAS = [
    ("Recursos Humanos", "Gestion de personas y bienestar."),
    ("Administracion", "Soporte administrativo y financiero."),
    ("Operaciones", "Ejecucion de la operacion diaria."),
]

_PROCESSES = [
    {
        "name": "Solicitud de vacaciones",
        "area": "Recursos Humanos",
        "category": "Gestion de personas",
        "description": "Proceso para solicitar y aprobar vacaciones del personal.",
        "objective": "Formalizar la solicitud y aprobacion de vacaciones.",
        "main_responsible": "Jefatura de RR.HH.",
        "frequency": "Segun demanda",
        "status": ProcessStatus.DOCUMENTADO,
    },
    {
        "name": "Onboarding de nuevo colaborador",
        "area": "Recursos Humanos",
        "category": "Incorporacion",
        "description": "Incorporacion y habilitacion de una persona recien contratada.",
        "objective": "Asegurar una incorporacion ordenada.",
        "main_responsible": "Analista de RR.HH.",
        "frequency": "Segun contrataciones",
        "status": ProcessStatus.EN_LEVANTAMIENTO,
    },
    {
        "name": "Evaluacion de desempeno",
        "area": "Recursos Humanos",
        "category": "Desarrollo",
        "description": "Ciclo de evaluacion del desempeno del personal.",
        "objective": "Medir y retroalimentar el desempeno.",
        "main_responsible": "Jefatura directa",
        "frequency": "Anual",
        "status": ProcessStatus.PENDIENTE_VALIDACION,
    },
    {
        "name": "Reembolso de gastos",
        "area": "Administracion",
        "category": "Finanzas",
        "description": "Solicitud y pago de reembolsos de gastos.",
        "objective": "Reembolsar gastos autorizados.",
        "main_responsible": "Administracion",
        "frequency": "Mensual",
        "status": ProcessStatus.BORRADOR,
    },
]


def run() -> None:
    db = SessionLocal()
    try:
        if db.query(Process).count() > 0:
            print("La base ya tiene procesos. No se cargan datos de demo.")
            return

        areas: dict[str, Area] = {}
        for name, desc in _AREAS:
            area = Area(name=name, description=desc)
            db.add(area)
            areas[name] = area
        db.flush()

        for i, data in enumerate(_PROCESSES, start=1):
            db.add(
                Process(
                    code=f"PRH-{i:04d}",
                    name=data["name"],
                    area_id=areas[data["area"]].id,
                    category=data["category"],
                    description=data["description"],
                    objective=data["objective"],
                    main_responsible=data["main_responsible"],
                    frequency=data["frequency"],
                    status=data["status"].value,
                    observations="[DEMO] Dato ficticio de demostracion.",
                )
            )
        db.commit()
        print(f"Datos de demo cargados: {len(_AREAS)} areas, {len(_PROCESSES)} procesos.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
