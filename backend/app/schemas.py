"""
BhimaVaani — Pydantic schemas for API request/response validation.
"""
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ─── LANGUAGE ─────────────────────────────────────────────────────────────────

class LanguageOut(BaseModel):
    code: str
    name_en: str
    name_native: str
    is_active: bool

    model_config = {"from_attributes": True}


# ─── SESSION ──────────────────────────────────────────────────────────────────

class SessionCreate(BaseModel):
    language_code: str = Field(pattern=r"^(hi|te)$")
    is_demo: bool = True


class SessionOut(BaseModel):
    id: str
    language_code: str
    stage: str
    status: str
    is_demo: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ─── TURN ─────────────────────────────────────────────────────────────────────

class TurnCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    is_voice: bool = False
    corrected_text: Optional[str] = Field(None, max_length=5000)

    @field_validator("text", "corrected_text", mode="before")
    @classmethod
    def strip_text(cls, v):
        if isinstance(v, str) and not v.strip():
            raise ValueError("Text cannot be blank")
        return v


class TurnOut(BaseModel):
    id: int
    session_id: str
    turn_number: int
    role: str
    raw_text: Optional[str]
    corrected_text: Optional[str]
    stage: str
    is_voice: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TurnResponse(BaseModel):
    """Full response from processing a user turn."""
    turn: TurnOut
    system_reply: TurnOut
    next_stage: str
    report_update: Optional[dict] = None
    claimready: Optional["ClaimReadyOut"] = None


# ─── CROP REPORT ──────────────────────────────────────────────────────────────

class CropReportOut(BaseModel):
    id: str
    session_id: str
    # A. Farmer
    farmer_name: Optional[str]
    mobile_number: Optional[str] = None
    state: Optional[str]
    district: Optional[str]
    mandal: Optional[str] = None
    village: Optional[str]
    address: Optional[str] = None
    # B. Farm
    farm_location_text: Optional[str]
    survey_number: Optional[str] = None
    land_area_acres: Optional[Decimal] = None
    ownership_status: Optional[str] = None
    # C. Crop
    crop_type: Optional[str]
    crop_variety: Optional[str]
    crop_season: Optional[str] = None
    sowing_date: Optional[date]
    crop_growth_stage: Optional[str] = None
    # D. Incident & E. Loss
    affected_area_acres: Optional[Decimal]
    incident_type: Optional[str]
    incident_date: Optional[date]
    incident_time: Optional[str] = None
    incident_description: Optional[str]
    incident_cause: Optional[str] = None
    loss_percentage: Optional[Decimal]
    estimated_affected_quantity: Optional[str] = None
    farmer_loss_estimate: Optional[str] = None
    loss_description: Optional[str]
    # F. Insurance
    pmfby_enrolled: Optional[str] = None
    insurance_policy_number: Optional[str]
    insurance_company: Optional[str]
    insured_crop_season: Optional[str] = None
    insured_crop: Optional[str] = None
    sum_insured: Optional[Decimal] = None
    # G. Local Officials
    patwari_name: Optional[str]
    patwari_contact: Optional[str] = None
    revenue_circle: Optional[str]
    witnesses: Optional[str]
    local_authority_info: Optional[str] = None
    additional_notes: Optional[str]
    # I. Farmer Declaration
    review_status: str = "draft"
    corrections_log: Optional[list[dict]] = None
    generation_consent: bool = False
    farmer_confirmed: bool
    confirmed_at: Optional[datetime]
    pdf_path: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CropReportUpdate(BaseModel):
    """Partial update from farmer corrections."""
    farmer_name: Optional[str] = None
    mobile_number: Optional[str] = None
    state: Optional[str] = None
    district: Optional[str] = None
    mandal: Optional[str] = None
    village: Optional[str] = None
    address: Optional[str] = None
    farm_location_text: Optional[str] = None
    survey_number: Optional[str] = None
    land_area_acres: Optional[Decimal] = Field(default=None, ge=0)
    ownership_status: Optional[str] = None
    crop_type: Optional[str] = None
    crop_variety: Optional[str] = None
    crop_season: Optional[str] = None
    sowing_date: Optional[date] = None
    crop_growth_stage: Optional[str] = None
    affected_area_acres: Optional[Decimal] = Field(default=None, ge=0)
    incident_type: Optional[str] = None
    incident_date: Optional[date] = None
    incident_time: Optional[str] = None
    incident_description: Optional[str] = None
    incident_cause: Optional[str] = None
    loss_percentage: Optional[Decimal] = Field(default=None, ge=0, le=100)
    estimated_affected_quantity: Optional[str] = None
    farmer_loss_estimate: Optional[str] = None
    loss_description: Optional[str] = None
    pmfby_enrolled: Optional[str] = Field(default=None, pattern=r"^(yes|no|unknown)$")
    insurance_policy_number: Optional[str] = None
    insurance_company: Optional[str] = None
    insured_crop_season: Optional[str] = None
    insured_crop: Optional[str] = None
    sum_insured: Optional[Decimal] = Field(default=None, ge=0)
    patwari_name: Optional[str] = None
    patwari_contact: Optional[str] = None
    revenue_circle: Optional[str] = None
    witnesses: Optional[str] = None
    local_authority_info: Optional[str] = None
    additional_notes: Optional[str] = None
    review_status: Optional[str] = Field(default=None, pattern=r"^(draft|reviewed|confirmed)$")
    generation_consent: Optional[bool] = None


class ConfirmReportRequest(BaseModel):
    confirmed: bool = True
    # Revision shown in the report preview; prevents confirming a stale draft.
    previewed_report_updated_at: datetime


# ─── EVIDENCE ─────────────────────────────────────────────────────────────────

class EvidenceFileOut(BaseModel):
    id: int
    report_id: str
    original_name: str
    mime_type: str
    size_bytes: int
    evidence_category: str = "crop_photo"
    description: Optional[str]
    uploaded_at: datetime

    model_config = {"from_attributes": True}


# ─── CLAIMREADY ───────────────────────────────────────────────────────────────

class MissingField(BaseModel):
    field: str
    label_en: str
    label_te: str
    importance: str  # "required" | "recommended"


class ClaimReadyOut(BaseModel):
    session_id: str
    score_pct: float
    is_claimready: bool
    missing_required: list[MissingField]
    missing_recommended: list[MissingField]
    checked_at: datetime

    # IMPORTANT: These fields must NEVER be set to True in this product
    is_insurance_eligible: bool = False       # Always False — not our determination
    is_claim_approved: bool = False           # Always False — not our determination
    is_damage_verified: bool = False          # Always False — not our determination

    disclaimer: str = (
        "ఈ నివేదిక రైతు అందించిన సమాచారం ఆధారంగా తయారు చేయబడింది. "
        "ఇది అధికారిక బీమా అర్హత లేదా పరిహారం హామీ కాదు."
    )


# ─── HEALTH ───────────────────────────────────────────────────────────────────

class HealthOut(BaseModel):
    status: str
    version: str = "2.0.0"
    db_connected: bool
    demo_mode: bool
    tts_provider: str
    timestamp: datetime


# ─── GEMINI CONTEXTUAL FOLLOW-UP ──────────────────────────────────────────────

VALID_FOLLOW_UP_FIELDS = {
    "farmer_name",
    "village",
    "district",
    "crop_type",
    "incident_type",
    "incident_date",
    "affected_area_acres",
    "loss_percentage",
}


class FollowUpQuestionItem(BaseModel):
    field: str
    question: str = Field(..., min_length=3, max_length=500)
    reason: str = Field(..., min_length=3, max_length=500)

    @field_validator("field")
    @classmethod
    def validate_field(cls, v: str) -> str:
        clean = v.strip().lower()
        if clean not in VALID_FOLLOW_UP_FIELDS:
            raise ValueError(f"Invalid follow-up field: {v}")
        return clean


class GeminiFollowUpResponse(BaseModel):
    follow_up_questions: list[FollowUpQuestionItem] = Field(
        default_factory=list, max_length=2
    )


class PMFBYIntimationOut(BaseModel):
    """PMFBY-oriented intimation summary prepared from the shared CropReport."""
    report_id: str
    session_id: str
    application_reference: Optional[str] = None
    reference_type: str = "application_generated_not_official_acknowledgement"
    is_official_submission: bool = False
    is_insurance_eligible: bool = False
    is_claim_approved: bool = False
    incident_category: Optional[str] = None
    incident_datetime: dict
    location_and_crop: dict
    damage_and_loss: dict
    insurance_details: dict
    evidence_references: list[dict]
    intimation_window_notice: dict
    missing_information: list[dict]
    next_steps: list[dict]
    official_channels: dict


# ─── TTS ──────────────────────────────────────────────────────────────────────

class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    language_code: str = Field(..., pattern=r"^(hi|te)$")

    @field_validator("text")
    @classmethod
    def strip_tts_text(cls, v: str) -> str:
        clean = v.strip()
        if not clean:
            raise ValueError("Text cannot be blank")
        return clean
