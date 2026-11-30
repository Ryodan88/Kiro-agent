"""Logica de negocio para Procesos: el corazon de ProcessHub.

Incluye la generacion del codigo automatico, el CRUD con borrado logico, el
listado con filtros, las transiciones de estado (con validacion, versionado y
auditoria) y la duplicacion de procesos.
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError, ValidationError
from app.models.activity import Activity
from app.models.decision import Decision, DecisionOutcome
from app.models.enums import AuditAction, ProcessStatus
from app.models.problem import Problem
from app.models.process import Process
from app.models.process_io import ProcessInput, ProcessOutput
from app.schemas.process import ProcessCreate, ProcessUpdate
from app.services import audit_service, version_service

CODE_PREFIX = "PRH"

# Estados que exigen que la ficha tenga un minimo de informacion completa.
_STATUSES_REQUIRING_MIN_FIELDS = {
    ProcessStatus.DOCUMENTADO,
    ProcessStatus.PENDIENTE_VALIDACION,
    ProcessStatus.VALIDADO,
    ProcessStatus.PREPARADO_CHATBOT,
}

# Campos minimos requeridos para avanzar mas alla de "en levantamiento".
_MIN_REQUIRED_FIELDS = {
    "description": "descripcion general",
    "objective": "objetivo",
    "main_responsible": "responsable principal",
}


@dataclass
class ProcessFilters:
    """Filtros opcionales para el listado de procesos."""

    q: str | None = None
    area_id: int | None = None
    status: str | None = None
    responsible: str | None = None


def create_from_ai_structure(db: Session, structure: dict) -> Process:
    """Crea un proceso completo a partir de la estructura propuesta por la IA.

    El proceso se guarda en estado 'pendiente de validacion' para revision
    humana. Crea tambien sus actividades, decisiones y problemas. Marca en las
    observaciones que fue generado por IA.
    """
    from app.models.activity import Activity
    from app.models.decision import Decision, DecisionOutcome
    from app.models.problem import Problem

    note = "[Generado por IA - pendiente de revision humana]"
    existing_obs = (structure.get("observations") or "").strip()
    observations = f"{note}\n{existing_obs}".strip()

    process = Process(
        code=_generate_code(db),
        name=structure["name"],
        status=ProcessStatus.PENDIENTE_VALIDACION.value,
        current_version=1,
        category=structure.get("category"),
        description=structure.get("description"),
        objective=structure.get("objective"),
        main_responsible=structure.get("main_responsible"),
        frequency=structure.get("frequency"),
        trigger_event=structure.get("trigger_event"),
        expected_result=structure.get("expected_result"),
        observations=observations,
    )
    db.add(process)
    db.flush()

    for i, act in enumerate(structure.get("activities", []), start=1):
        db.add(
            Activity(
                process_id=process.id,
                name=act["name"],
                description=act.get("description"),
                order_index=i,
                type=act.get("type", "manual"),
                responsible_role=act.get("responsible_role"),
            )
        )

    for dec in structure.get("decisions", []):
        decision = Decision(process_id=process.id, question=dec["question"])
        db.add(decision)
        db.flush()
        for outcome in dec.get("outcomes", []):
            db.add(
                DecisionOutcome(
                    decision_id=decision.id,
                    label=outcome["label"],
                    result_description=outcome.get("result_description"),
                )
            )

    for prob in structure.get("problems", []):
        db.add(
            Problem(
                process_id=process.id,
                category=prob.get("category", "otros"),
                description=prob["description"],
            )
        )

    audit_service.record(
        db,
        entity_type="process",
        entity_id=process.id,
        action=AuditAction.CREATE,
        changes={"source": "ai"},
    )
    db.commit()
    db.refresh(process)
    return process


# --- Lectura -----------------------------------------------------------------


def _active(stmt):
    """Agrega la condicion de 'no eliminado' (soft delete) a una consulta."""
    return stmt.where(Process.deleted_at.is_(None))


def get_process(db: Session, process_id: int) -> Process:
    """Obtiene un proceso activo por id o lanza NotFoundError."""
    process = db.scalar(_active(select(Process).where(Process.id == process_id)))
    if process is None:
        raise NotFoundError(f"No existe el proceso con id {process_id}")
    return process


def list_processes(
    db: Session, filters: ProcessFilters, *, offset: int = 0, limit: int = 50
) -> tuple[list[Process], int]:
    """Lista procesos activos aplicando filtros y paginacion.

    Devuelve la pagina de resultados y el total de coincidencias.
    """
    conditions = []
    if filters.q:
        like = f"%{filters.q}%"
        conditions.append(or_(Process.name.ilike(like), Process.code.ilike(like)))
    if filters.area_id is not None:
        conditions.append(Process.area_id == filters.area_id)
    if filters.status:
        conditions.append(Process.status == filters.status)
    if filters.responsible:
        conditions.append(Process.main_responsible.ilike(f"%{filters.responsible}%"))

    base = _active(select(Process))
    for cond in conditions:
        base = base.where(cond)

    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    rows = db.scalars(
        base.order_by(Process.updated_at.desc()).offset(offset).limit(limit)
    )
    return list(rows), total


# --- Creacion y edicion ------------------------------------------------------


def _generate_code(db: Session) -> str:
    """Genera un codigo unico tipo 'PRH-0001' a partir del maximo existente."""
    like = f"{CODE_PREFIX}-%"
    codes = db.scalars(select(Process.code).where(Process.code.like(like)))
    max_num = 0
    for code in codes:
        suffix = code.split("-", 1)[-1]
        if suffix.isdigit():
            max_num = max(max_num, int(suffix))
    return f"{CODE_PREFIX}-{max_num + 1:04d}"


def create_process(db: Session, data: ProcessCreate) -> Process:
    """Crea un proceso. Solo el nombre es obligatorio (resto: borrador)."""
    process = Process(
        code=_generate_code(db),
        status=ProcessStatus.BORRADOR.value,
        current_version=1,
        **data.model_dump(),
    )
    db.add(process)
    db.flush()
    audit_service.record(
        db, entity_type="process", entity_id=process.id, action=AuditAction.CREATE
    )
    db.commit()
    db.refresh(process)
    return process


def update_process(db: Session, process_id: int, data: ProcessUpdate) -> Process:
    """Actualiza los campos enviados de un proceso."""
    process = get_process(db, process_id)
    changes = data.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(process, field, value)
    db.flush()
    audit_service.record(
        db,
        entity_type="process",
        entity_id=process.id,
        action=AuditAction.UPDATE,
        changes={"fields": list(changes.keys())},
    )
    db.commit()
    db.refresh(process)
    return process


def delete_process(db: Session, process_id: int) -> None:
    """Elimina logicamente un proceso (soft delete)."""
    process = get_process(db, process_id)
    process.deleted_at = func.now()
    db.flush()
    audit_service.record(
        db, entity_type="process", entity_id=process.id, action=AuditAction.DELETE
    )
    db.commit()


# --- Transicion de estado ----------------------------------------------------


def _flag_related_knowledge_outdated(db: Session, process_id: int) -> None:
    """Marca como desactualizados los contenidos validados/publicables del proceso.

    Cuando el proceso cambia, su conocimiento asociado puede haber quedado
    obsoleto; se marca para que alguien lo revise.
    """
    from app.models.enums import KnowledgeStatus
    from app.models.knowledge import KnowledgeEntry

    affected = db.scalars(
        select(KnowledgeEntry).where(
            KnowledgeEntry.process_id == process_id,
            KnowledgeEntry.status.in_(
                [KnowledgeStatus.VALIDADO.value, KnowledgeStatus.PUBLICABLE.value]
            ),
        )
    )
    for entry in affected:
        entry.status = KnowledgeStatus.DESACTUALIZADO.value


def _missing_min_fields(process: Process) -> list[str]:
    """Devuelve las etiquetas de los campos minimos que faltan."""
    return [
        label
        for field, label in _MIN_REQUIRED_FIELDS.items()
        if not (getattr(process, field) or "").strip()
    ]


def change_status(
    db: Session, process_id: int, new_status: ProcessStatus, *, observations: str | None = None
) -> Process:
    """Cambia el estado de un proceso, validando los campos minimos.

    Al avanzar a documentado o superior, exige la informacion minima. Cada
    cambio genera una version y un registro de auditoria.
    """
    process = get_process(db, process_id)
    previous = process.status

    if new_status in _STATUSES_REQUIRING_MIN_FIELDS:
        missing = _missing_min_fields(process)
        if missing:
            raise ValidationError(
                "Para avanzar el estado faltan campos obligatorios: "
                + ", ".join(missing)
            )

    process.status = new_status.value
    _flag_related_knowledge_outdated(db, process.id)
    version_service.create_version(
        db,
        process,
        change_summary=f"Cambio de estado: {previous} -> {new_status.value}",
        previous_status=previous,
        new_status=new_status.value,
        observations=observations,
    )
    audit_service.record(
        db,
        entity_type="process",
        entity_id=process.id,
        action=AuditAction.STATUS_CHANGE,
        changes={"from": previous, "to": new_status.value},
    )
    db.commit()
    db.refresh(process)
    return process


# --- Duplicacion -------------------------------------------------------------


def duplicate_process(db: Session, process_id: int) -> Process:
    """Duplica la ficha y sus entidades hijas con un nuevo codigo y en borrador.

    No copia el historial de versiones ni el flujograma.
    """
    original = get_process(db, process_id)

    copy = Process(
        code=_generate_code(db),
        name=f"{original.name} (copia)",
        area_id=original.area_id,
        category=original.category,
        description=original.description,
        objective=original.objective,
        main_responsible=original.main_responsible,
        frequency=original.frequency,
        status=ProcessStatus.BORRADOR.value,
        current_version=1,
        trigger_event=original.trigger_event,
        prerequisites=original.prerequisites,
        required_inputs=original.required_inputs,
        systems=original.systems,
        expected_result=original.expected_result,
        target_user_area=original.target_user_area,
        observations=original.observations,
    )
    db.add(copy)
    db.flush()

    # Copia de actividades conservando el orden.
    for act in db.scalars(
        select(Activity).where(Activity.process_id == original.id).order_by(Activity.order_index)
    ):
        db.add(
            Activity(
                process_id=copy.id,
                name=act.name,
                description=act.description,
                order_index=act.order_index,
                responsible_role=act.responsible_role,
                area=act.area,
                type=act.type,
                required_input=act.required_input,
                generated_output=act.generated_output,
                system_used=act.system_used,
                estimated_time=act.estimated_time,
                observations=act.observations,
            )
        )

    # Copia de decisiones y sus resultados.
    for dec in db.scalars(select(Decision).where(Decision.process_id == original.id)):
        new_dec = Decision(
            process_id=copy.id, question=dec.question, description=dec.description
        )
        db.add(new_dec)
        db.flush()
        for out in db.scalars(
            select(DecisionOutcome).where(DecisionOutcome.decision_id == dec.id)
        ):
            db.add(
                DecisionOutcome(
                    decision_id=new_dec.id,
                    label=out.label,
                    result_description=out.result_description,
                )
            )

    # Copia de entradas, salidas y problemas.
    for inp in db.scalars(select(ProcessInput).where(ProcessInput.process_id == original.id)):
        db.add(
            ProcessInput(
                process_id=copy.id, name=inp.name, description=inp.description, source=inp.source
            )
        )
    for out in db.scalars(select(ProcessOutput).where(ProcessOutput.process_id == original.id)):
        db.add(
            ProcessOutput(
                process_id=copy.id,
                name=out.name,
                description=out.description,
                destination=out.destination,
            )
        )
    for prob in db.scalars(select(Problem).where(Problem.process_id == original.id)):
        db.add(
            Problem(process_id=copy.id, category=prob.category, description=prob.description)
        )

    audit_service.record(
        db,
        entity_type="process",
        entity_id=copy.id,
        action=AuditAction.CREATE,
        changes={"duplicated_from": original.id},
    )
    db.commit()
    db.refresh(copy)
    return copy
