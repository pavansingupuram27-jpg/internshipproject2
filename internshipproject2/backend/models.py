"""SQLAlchemy ORM models for the resume parser."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for all ORM models."""


class Candidate(Base):
    """Represents one parsed resume record."""

    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str | None] = mapped_column(String(200), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    address: Mapped[str | None] = mapped_column(Text(), nullable=True)
    linkedin: Mapped[str | None] = mapped_column(String(300), nullable=True)
    github: Mapped[str | None] = mapped_column(String(300), nullable=True)
    education: Mapped[str | None] = mapped_column(Text(), nullable=True)
    experience: Mapped[str | None] = mapped_column(Text(), nullable=True)
    skills: Mapped[str | None] = mapped_column(Text(), nullable=True)
    certifications: Mapped[str | None] = mapped_column(Text(), nullable=True)
    languages: Mapped[str | None] = mapped_column(Text(), nullable=True)
    projects: Mapped[str | None] = mapped_column(Text(), nullable=True)
    resume_file: Mapped[str | None] = mapped_column(String(500), nullable=True)
    summary: Mapped[str | None] = mapped_column(Text(), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
