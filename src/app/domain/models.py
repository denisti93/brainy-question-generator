from datetime import datetime
import uuid
from enum import Enum

from sqlalchemy import String, ForeignKey, Index, Integer, Text, DateTime
from sqlalchemy.orm import Mapped, relationship, mapped_column
from sqlalchemy.dialects.postgresql import UUID, JSONB

from src.app.db import Base


class QuestionStatus(str, Enum):
    draft = "draft"
    approved = "approved"
    rejected = "rejected"

class TaskStatus(str, Enum):
    queued = "queued"
    running = "running"
    done = "done"
    failed = "failed"

class QuestionType(str, Enum):
    cloze = "cloze"
    match = "match"
    true_false = "true-false"
    similar_choice = "similar_choice"
    free_response = "free_response"
    audio_explain = "audio_explain"

class Trail(Base):
    __tablename__ = "trails"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    topics: Mapped[list["Topic"]] = relationship(back_populates="trail", cascade="all, delete-orphan")


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(160), unique=True, nullable=False)
    trail_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("trails.id"), nullable=False)

    trail: Mapped["Trail"] = relationship(back_populates="topics")


class Subtopic(Base):
    __tablename__ = "subtopics"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("topics.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)

    topic: Mapped["Topic"] = relationship(back_populates="subtopics")
    questions: Mapped[list["Question"]] = relationship(back_populates="subtopic", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_subtopics_topic_id", "topic_id"),)


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subtopic_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("subtopics.id"), nullable=False)

    qtype: Mapped[str] = mapped_column(String(40), nullable=False)        # QuestionType value
    difficulty: Mapped[int] = mapped_column(Integer, nullable=False)      # 1..5
    status: Mapped[str] = mapped_column(String(20), nullable=False, default=QuestionStatus.draft.value)

    # JSON “contrato” do enunciado/alternativas etc.
    content: Mapped[dict] = mapped_column(JSONB, nullable=False)
    answer_key: Mapped[dict] = mapped_column(JSONB, nullable=False)

    rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    sources: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)  # ids/trechos do RAG (Step 2)

    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    subtopic: Mapped["Subtopic"] = relationship(back_populates="questions")

    __table_args__ = (
        Index("ix_questions_subtopic_type_diff_status", "subtopic_id", "qtype", "difficulty", "status"),
    )


class GenerationTask(Base):
    __tablename__ = "generation_tasks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    subtopic_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("subtopics.id"), nullable=False)
    qtype: Mapped[str] = mapped_column(String(40), nullable=False)
    difficulty: Mapped[int] = mapped_column(Integer, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)

    status: Mapped[str] = mapped_column(String(20), nullable=False, default=TaskStatus.queued.value)
    attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    locked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    locked_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    error_last: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_generation_tasks_status", "status"),
        Index("ix_generation_tasks_subtopic_type_diff", "subtopic_id", "qtype", "difficulty"),
    )