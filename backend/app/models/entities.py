from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
)
from sqlalchemy.orm import relationship

from app.database.connection import Base


def _now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)

    # ORM relationships
    ideas = relationship("Idea", back_populates="user", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")


class Idea(Base):
    __tablename__ = "ideas"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    payload = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)

    # ORM relationships
    user = relationship("User", back_populates="ideas")
    reports = relationship("Report", back_populates="idea", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_ideas_user_id_created_at", "user_id", "created_at"),
    )


class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True)
    idea_id = Column(Integer, ForeignKey("ideas.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    overall_score = Column(Float, nullable=False)
    data = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)

    # ORM relationships
    idea = relationship("Idea", back_populates="reports")
    user = relationship("User", back_populates="reports")

    __table_args__ = (
        Index("ix_reports_user_id_created_at", "user_id", "created_at"),
        Index("ix_reports_idea_id_created_at", "idea_id", "created_at"),
    )


class PilotFeedback(Base):
    __tablename__ = "pilot_feedback"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    idea_id = Column(Integer, ForeignKey("ideas.id"), index=True, nullable=True)
    report_id = Column(Integer, ForeignKey("reports.id"), index=True, nullable=True)
    report_usefulness = Column(Integer, nullable=False)  # 1 to 5 scale
    classification_accurate = Column(Boolean, nullable=False)
    financial_clarity = Column(Integer, nullable=False)  # 1 to 5 scale
    market_research_usefulness = Column(Integer, nullable=False)  # 1 to 5 scale
    recommendation_relevance = Column(Integer, nullable=False)  # 1 to 5 scale
    missing_information = Column(String(1000), nullable=True)
    confusing_outputs = Column(String(1000), nullable=True)
    overall_trust_score = Column(Integer, nullable=False)  # 1 to 5 scale
    comments = Column(String(2000), nullable=True)
    created_at = Column(DateTime(timezone=True), default=_now)

    # ORM relationships
    user = relationship("User")
    idea = relationship("Idea")
    report = relationship("Report")

    __table_args__ = (
        Index("ix_pilot_feedback_user_id_created_at", "user_id", "created_at"),
    )


class DatasetRegistryEntry(Base):
    __tablename__ = "dataset_registry"
    id = Column(String(50), primary_key=True)
    name = Column(String(200), nullable=False)
    source_organization = Column(String(200), nullable=False)
    source_url = Column(String(500), nullable=False)
    access_method = Column(String(50), nullable=False)
    dataset_description = Column(String(1000), nullable=False)
    dataset_type = Column(String(100), nullable=False)
    license = Column(String(100), nullable=False)
    license_restrictions = Column(String(500), nullable=False)
    commercial_usage = Column(String(100), nullable=False)
    geographic_coverage = Column(String(200), nullable=False)
    industry_coverage = Column(String(200), nullable=False)
    dataset_version = Column(String(50), nullable=False)
    total_records = Column(Integer, default=0)
    records_processed = Column(Integer, default=0)
    records_rejected = Column(Integer, default=0)
    data_quality_score = Column(Float, default=100.0)
    sync_status = Column(String(50), default="SYNCED")
    last_successful_sync = Column(DateTime(timezone=True), default=_now)
    schema_definition = Column(JSON, nullable=True)
    provenance_metadata = Column(JSON, nullable=True)
