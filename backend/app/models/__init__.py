"""Modelos ORM de ProcessHub.

Importa todos los modelos para que queden registrados en ``Base.metadata``
(necesario para Alembic y para la creacion del esquema).
"""

from app.models.activity import Activity
from app.models.area import Area
from app.models.audit import AuditLog
from app.models.decision import Decision, DecisionOutcome
from app.models.diagram import DiagramEdge, DiagramNode, ProcessDiagram
from app.models.document import Document
from app.models.improvement import ImprovementOpportunity
from app.models.knowledge import KnowledgeEntry, KnowledgeStep
from app.models.note import Note
from app.models.problem import Problem
from app.models.process import Process
from app.models.process_io import ProcessInput, ProcessOutput
from app.models.process_participant import ProcessParticipant
from app.models.task import Task
from app.models.validation import Validation
from app.models.version import ProcessVersion

__all__ = [
    "Activity",
    "Area",
    "AuditLog",
    "Decision",
    "DecisionOutcome",
    "DiagramEdge",
    "DiagramNode",
    "Document",
    "ImprovementOpportunity",
    "KnowledgeEntry",
    "KnowledgeStep",
    "Note",
    "Problem",
    "Process",
    "ProcessDiagram",
    "ProcessInput",
    "ProcessOutput",
    "ProcessParticipant",
    "ProcessVersion",
    "Task",
    "Validation",
]
