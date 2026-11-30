"""Carga datos ficticios de demostracion.

Uso:
    python -m app.seed

Crea areas y procesos de RR.HH. de ejemplo (ficticios, sin datos personales
reales) con actividades, decisiones, problemas, oportunidades de mejora y
contenidos de conocimiento, para poder explorar la aplicacion con datos.
Todos los registros se marcan como demostracion y no contienen informacion
personal, sensible ni confidencial.
"""

from __future__ import annotations

from app.core.database import SessionLocal
from app.models.activity import Activity
from app.models.area import Area
from app.models.decision import Decision, DecisionOutcome
from app.models.enums import (
    ActivityType,
    ImprovementPriority,
    ImprovementStatus,
    KnowledgeStatus,
    ProblemCategory,
    ProcessStatus,
)
from app.models.improvement import ImprovementOpportunity
from app.models.knowledge import KnowledgeEntry, KnowledgeStep
from app.models.problem import Problem
from app.models.process import Process

_AREAS = [
    ("Recursos Humanos", "Gestion de personas y bienestar."),
    ("Administracion", "Soporte administrativo y financiero."),
    ("Operaciones", "Ejecucion de la operacion diaria."),
]


def _seed_vacaciones(db, area_id: int) -> None:
    """Proceso completo de ejemplo: solicitud de vacaciones."""
    proc = Process(
        code="PRH-0001",
        name="Solicitud de vacaciones",
        area_id=area_id,
        category="Gestion de personas",
        description="Proceso para solicitar y aprobar vacaciones del personal.",
        objective="Formalizar la solicitud y aprobacion de vacaciones.",
        main_responsible="Jefatura de RR.HH.",
        frequency="Segun demanda",
        status=ProcessStatus.DOCUMENTADO.value,
        trigger_event="El colaborador decide tomar vacaciones.",
        expected_result="Vacaciones aprobadas y registradas.",
        observations="[DEMO] Dato ficticio de demostracion.",
    )
    db.add(proc)
    db.flush()

    a1 = Activity(
        process_id=proc.id, name="Completar solicitud", order_index=1,
        type=ActivityType.MANUAL.value, responsible_role="Colaborador",
        description="El colaborador completa el formulario de solicitud.",
    )
    decision = Decision(
        process_id=proc.id, question="¿La solicitud cumple los requisitos?",
        description="Se revisan fechas, saldo de dias y cobertura.",
    )
    db.add_all([a1, decision])
    db.flush()
    db.add_all(
        [
            DecisionOutcome(decision_id=decision.id, label="Si", result_description="Aprobar"),
            DecisionOutcome(decision_id=decision.id, label="No", result_description="Rechazar"),
        ]
    )
    a2 = Activity(
        process_id=proc.id, name="Revisar y decidir", order_index=2,
        type=ActivityType.DECISION.value, responsible_role="Jefatura", decision_id=decision.id,
    )
    a3 = Activity(
        process_id=proc.id, name="Registrar aprobacion", order_index=3,
        type=ActivityType.APROBACION.value, responsible_role="RR.HH.",
    )
    db.add_all([a2, a3])

    db.add(
        Problem(
            process_id=proc.id, category=ProblemCategory.DEMORA.value,
            description="Las aprobaciones se demoran por falta de respaldo de la jefatura.",
        )
    )
    db.add(
        ImprovementOpportunity(
            process_id=proc.id, problem_statement="Aprobaciones manuales lentas",
            proposal="Habilitar aprobacion digital con recordatorios.",
            priority=ImprovementPriority.ALTA.value, status=ImprovementStatus.IDENTIFICADO.value,
        )
    )

    k = KnowledgeEntry(
        process_id=proc.id, title="¿Como se solicitan las vacaciones?",
        category="Gestion de personas",
        topic_question="¿Como se solicitan las vacaciones?",
        answer_explanation="Segun el procedimiento oficial disponible.",
        info_responsible="RR.HH.", status=KnowledgeStatus.BORRADOR.value,
        pending_confirmation=True,
        observations="[DEMO] Pendiente de confirmar con la documentacion oficial.",
    )
    db.add(k)
    db.flush()
    pasos = [
        "Identificar el canal oficial.",
        "Ingresar la informacion requerida.",
        "Enviar la solicitud.",
        "Esperar la aprobacion.",
    ]
    for i, texto in enumerate(pasos, start=1):
        db.add(KnowledgeStep(knowledge_entry_id=k.id, order_index=i, text=texto))


def _seed_simple(db, areas: dict) -> None:
    """Otros procesos de ejemplo en distintos estados."""
    items = [
        ("PRH-0002", "Onboarding de nuevo colaborador", "Recursos Humanos",
         ProcessStatus.EN_LEVANTAMIENTO),
        ("PRH-0003", "Evaluacion de desempeno", "Recursos Humanos",
         ProcessStatus.PENDIENTE_VALIDACION),
        ("PRH-0004", "Reembolso de gastos", "Administracion", ProcessStatus.BORRADOR),
        ("PRH-0005", "Gestion de turnos", "Operaciones", ProcessStatus.VALIDADO),
    ]
    for code, name, area, status in items:
        db.add(
            Process(
                code=code, name=name, area_id=areas[area].id, status=status.value,
                description=f"Proceso de {name.lower()}.",
                main_responsible="Equipo responsable",
                observations="[DEMO] Dato ficticio de demostracion.",
            )
        )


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

        _seed_vacaciones(db, areas["Recursos Humanos"].id)
        _seed_simple(db, areas)
        db.commit()
        print("Datos de demo cargados: 3 areas, 5 procesos, con actividades, decisiones, "
              "problemas, mejoras y conocimiento.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
