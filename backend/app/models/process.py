"""Modelo de Process: entidad central de ProcessHub."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import SoftDeleteMixin, TimestampMixin, enum_check
from app.models.enums import ProcessStatus

if TYPE_CHECKING:
    from app.models.activity import Activity
    from app.models.area import Area
    from app.models.decision import Decision
    from app.models.diagram import ProcessDiagram
    from app.models.document import Document
    from app.models.improvement import ImprovementOpportunity
    from app.models.knowledge import KnowledgeEntry
    from app.models.problem import Problem
    from app.models.process_io import ProcessInput, ProcessOutput
    from app.models.process_participant import ProcessParticipant
    from app.models.version import ProcessVersion


class Process(Base, TimestampMixin, SoftDeleteMixin):
    """Ficha de un proceso organizacional.

    Reune los datos de identificacion y contexto, y es el centro de las
    relaciones con actividades, decisiones, entradas/salidas, problemas,
    oportunidades, documentos, conocimiento, versiones y su flujograma.
    """

    __tablename__ = "processes"
    __table_args__ = (
        CheckConstraint(
            enum_check("status", ProcessStatus.values()),
            name="ck_processes_status",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)

    area_id: Mapped[int | None] = mapped_column(
        ForeignKey("areas.id"), index=True, nullable=True
    )

    # Identificacion
    category: Mapped[str | None] = mapped_column(String(150), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    objective: Mapped[str | None] = mapped_column(Text, nullable=True)
    main_responsible: Mapped[str | None] = mapped_column(String(200), nullable=True)
    frequency: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), default=ProcessStatus.BORRADOR.value, index=True, nullable=False
    )
    current_version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Contexto del proceso
    trigger_event: Mapped[str | None] = mapped_column(Text, nullable=True)
    prerequisites: Mapped[str | None] = mapped_column(Text, nullable=True)
    required_inputs: Mapped[str | None] = mapped_column(Text, nullable=True)
    systems: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_result: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_user_area: Mapped[str | None] = mapped_column(String(200), nullable=True)

    observations: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relaciones
    area: Mapped[Area | None] = relationship(back_populates="processes")
    participants: Mapped[list[ProcessParticipant]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    activities: Mapped[list[Activity]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    decisions: Mapped[list[Decision]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    inputs: Mapped[list[ProcessInput]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    outputs: Mapped[list[ProcessOutput]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    problems: Mapped[list[Problem]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    improvements: Mapped[list[ImprovementOpportunity]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    documents: Mapped[list[Document]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    knowledge_entries: Mapped[list[KnowledgeEntry]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    versions: Mapped[list[ProcessVersion]] = relationship(
        back_populates="process", cascade="all, delete-orphan"
    )
    diagram: Mapped[ProcessDiagram | None] = relationship(
        back_populates="process", cascade="all, delete-orphan", uselist=False
    )
