from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, ForeignKey, Integer, String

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


class Idea(Base):
    __tablename__ = "ideas"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    title = Column(String(200), nullable=False)
    payload = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)


class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True)
    idea_id = Column(Integer, ForeignKey("ideas.id"), index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=False)
    overall_score = Column(Float, nullable=False)
    data = Column(JSON, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_now)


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
