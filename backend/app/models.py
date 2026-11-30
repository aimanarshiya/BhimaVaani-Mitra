"""
BhimaVaani — SQLAlchemy ORM models.
Mirrors mysql/init/01_schema.sql exactly.
"""
import uuid
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from app.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Language(Base):
    __tablename__ = "languages"

    code = Column(String(10), primary_key=True)
    name_en = Column(String(100), nullable=False)
    name_native = Column(String(100), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)


class Session(Base):
    __tablename__ = "sessions"

    id = Column(String(36), primary_key=True, default=_uuid)
    language_code = Column(String(10), ForeignKey("languages.code"), nullable=False, default="te")
    stage = Column(String(50), nullable=False, default="STAGE_1_GREETING")
    status = Column(Enum("active", "completed", "abandoned"), nullable=False, default="active")
    is_demo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    turns = relationship("ConversationTurn", back_populates="session", cascade="all, delete-orphan")
    report = relationship("CropReport", back_populates="session", uselist=False, cascade="all, delete-orphan")
    claimready_checks = relationship("ClaimReadyCheck", back_populates="session", cascade="all, delete-orphan")


class ConversationTurn(Base):
    __tablename__ = "conversation_turns"

    # SQLite tests require INTEGER PRIMARY KEY for autoincrement semantics;
    # MySQL retains the BIGINT schema type used by production.
    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    turn_number = Column(Integer, nullable=False)
    role = Column(Enum("system", "user"), nullable=False)
    raw_text = Column(Text, nullable=True)
    corrected_text = Column(Text, nullable=True)
    text_en = Column(Text, nullable=True)
    stage = Column(String(50), nullable=False)
    is_voice = Column(Boolean, nullable=False, default=False)
    audio_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    session = relationship("Session", back_populates="turns")


class CropReport(Base):
    __tablename__ = "crop_reports"

    id = Column(String(36), primary_key=True, default=_uuid)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False, unique=True)

    # A. Farmer identity
    farmer_name = Column(String(255), nullable=True)
    mobile_number = Column(String(20), nullable=True)

    # Location
    state = Column(String(100), nullable=True)
    district = Column(String(100), nullable=True)
    mandal = Column(String(100), nullable=True)
    village = Column(String(255), nullable=True)
    address = Column(Text, nullable=True)

    # B. Farm
    farm_location_text = Column(Text, nullable=True)
    survey_number = Column(String(100), nullable=True)
    land_area_acres = Column(Numeric(10, 2), nullable=True)
    ownership_status = Column(String(100), nullable=True)

    # C. Crop
    crop_type = Column(String(255), nullable=True)
    crop_variety = Column(String(255), nullable=True)
    crop_season = Column(String(50), nullable=True)
    sowing_date = Column(Date, nullable=True)
    crop_growth_stage = Column(String(100), nullable=True)

    # D. Incident & E. Loss
    affected_area_acres = Column(Numeric(10, 2), nullable=True)
    incident_type = Column(String(255), nullable=True)
    incident_date = Column(Date, nullable=True)
    incident_time = Column(String(50), nullable=True)
    incident_description = Column(Text, nullable=True)
    incident_cause = Column(String(255), nullable=True)
    loss_percentage = Column(Numeric(5, 2), nullable=True)
    estimated_affected_quantity = Column(String(150), nullable=True)
    farmer_loss_estimate = Column(String(255), nullable=True)
    loss_description = Column(Text, nullable=True)

    # F. Insurance (conditional / optional)
    pmfby_enrolled = Column(String(20), nullable=True)
    insurance_policy_number = Column(String(100), nullable=True)
    insurance_company = Column(String(255), nullable=True)
    insured_crop_season = Column(String(50), nullable=True)
    insured_crop = Column(String(255), nullable=True)
    sum_insured = Column(Numeric(12, 2), nullable=True)

    # G. Administrative / Local officials (optional)
    patwari_name = Column(String(255), nullable=True)
    patwari_contact = Column(String(100), nullable=True)
    revenue_circle = Column(String(255), nullable=True)
    witnesses = Column(Text, nullable=True)
    local_authority_info = Column(Text, nullable=True)
    additional_notes = Column(Text, nullable=True)

    # I. Farmer declaration & status
    review_status = Column(String(30), nullable=False, default="draft")
    corrections_log = Column(JSON, nullable=True)
    generation_consent = Column(Boolean, nullable=False, default=False)
    farmer_confirmed = Column(Boolean, nullable=False, default=False)
    confirmed_at = Column(DateTime, nullable=True)
    pdf_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    session = relationship("Session", back_populates="report")
    evidence_files = relationship("EvidenceFile", back_populates="report", cascade="all, delete-orphan")


class EvidenceFile(Base):
    __tablename__ = "evidence_files"

    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    report_id = Column(String(36), ForeignKey("crop_reports.id", ondelete="CASCADE"), nullable=False)
    original_name = Column(String(500), nullable=False)
    stored_path = Column(String(500), nullable=False)
    mime_type = Column(String(100), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    evidence_category = Column(String(50), nullable=False, default="crop_photo")
    description = Column(Text, nullable=True)
    uploaded_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    report = relationship("CropReport", back_populates="evidence_files")


class ClaimReadyCheck(Base):
    __tablename__ = "claimready_checks"

    id = Column(BigInteger().with_variant(Integer, "sqlite"), primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("sessions.id", ondelete="CASCADE"), nullable=False)
    checked_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    score_pct = Column(Numeric(5, 2), nullable=False, default=0.00)
    is_claimready = Column(Boolean, nullable=False, default=False)
    missing_required = Column(JSON, nullable=True)
    missing_recommended = Column(JSON, nullable=True)

    session = relationship("Session", back_populates="claimready_checks")


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    session_id = Column(String(36), nullable=True)
    event_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
