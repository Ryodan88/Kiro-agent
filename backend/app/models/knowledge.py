"""Modelos de la base de conocimiento: contenidos y sus pasos."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import TimestampMixin, enum_check
from app.models.enums import KnowledgeStatus

if TYPE_CHECKING:
    from app.models.document import Document
    from app.models.process import Process


class KnowledgeEntry(Base, TimestampMixin):
    """Contenido de conocimiento preparado para una futura ingesta por chatbot."""

    __tablename__ = "knowledge_entries"
    __table_args__ = (
        CheckConstraint(
            enum_check("status", KnowledgeStatus.values()), name="ck_knowledge_status"
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    process_id: Mapped[int | None] = mapped_column(
        ForeignKey("processes.id"), index=True, nullable=True
    )

    title: Mapped[str] = mapped_column(String(250), nullable=False)
    category: Mapped[str | None] = mapped_column(String(150), nullable=True)
    topic_question: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer_explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    info_responsible: Mapped[str | None] = mapped_column(String(200), nullable=True)
    document_id: Mapped[int | None] = mapped_column(
        ForeignKey("documents.id"), nullable=True
    )
    review_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(
        String(30), default=KnowledgeStatus.BORRADOR.value, index=True, nullable=False
    )
    pending_confirmation: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    observations: Mapped[str | None] = mapped_column(Text, nullable=True)

    process: Mapped[Process | None] = relationship(back_populates="knowledge_entries")
    document: Mapped[Document | None] = relationship()
    steps: Mapped[list[KnowledgeStep]] = relationship(
        back_populates="entry", cascade="all, delete-orphan", order_by="KnowledgeStep.order_index"
    )


class KnowledgeStep(Base, TimestampMixin):
    """Paso ordenado dentro de un contenido de conocimiento."""

    __tablename__ = "knowledge_steps"

    id: Mapped[int] = mapped_column(primary_key=True)
    knowledge_entry_id: Mapped[int] = mapped_column(
        ForeignKey("knowledge_entries.id"), index=True, nullable=False
    )
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)

    entry: Mapped[KnowledgeEntry] = relationship(back_populates="steps")
