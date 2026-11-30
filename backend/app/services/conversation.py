"""
BhimaVaani — Conversation State Machine.
Deterministic 9-stage flow. No LLM. AI assistance is input-only (never overrides validation).

Stages:
  STAGE_1_GREETING  → System greets, asks name
  STAGE_2_NAME      → Collects farmer name
  STAGE_3_LOCATION  → Collects village + district
  STAGE_4_CROP      → Collects crop type
  STAGE_5_INCIDENT  → Collects incident type
  STAGE_6_DATE      → Collects incident date
  STAGE_7_AREA      → Collects affected area
  STAGE_8_EVIDENCE  → Notes evidence (upload handled separately)
  STAGE_9_CONFIRM   → Reads back, waits for confirmation
  COMPLETE          → Report confirmed
"""
import logging
from dataclasses import asdict
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.languages.hi.language import HindiLanguage
from app.languages.te.language import TeluguLanguage
from app.models import ConversationTurn, CropReport, Session
from app.services.extractor import EntityExtractor, ExtractedFields
from app.services.gemini import GeminiFollowUpService

logger = logging.getLogger(__name__)

# Stage order (excluding COMPLETE)
STAGES = [
    "STAGE_1_GREETING",
    "STAGE_2_NAME",
    "STAGE_3_LOCATION",
    "STAGE_4_CROP",
    "STAGE_5_INCIDENT",
    "STAGE_6_DATE",
    "STAGE_7_AREA",
    "STAGE_8_EVIDENCE",
    "STAGE_9_CONFIRM",
    "COMPLETE",
]

SKIP_WORDS = {"skip", "తర్వాత", "తర్వాత చెప్తాను", "లేదు", "తెలియదు", "no", "none", "छोड़ें", "बाद में", "नहीं पता", "पता नहीं", "नहीं"}


def _get_language(code: str):
    """Return an explicitly supported language without fallback."""
    if code == "hi":
        return HindiLanguage()
    if code == "te":
        return TeluguLanguage()
    raise ValueError(f"Unsupported language code: {code}")


def _next_stage(current: str) -> str:
    try:
        idx = STAGES.index(current)
        if idx + 1 < len(STAGES):
            return STAGES[idx + 1]
    except ValueError:
        pass
    return "COMPLETE"


class ConversationService:
    def __init__(self, db: AsyncSession, gemini_service: Optional[GeminiFollowUpService] = None):
        self.db = db
        self.extractor = EntityExtractor()
        self.gemini_service = gemini_service or GeminiFollowUpService()

    async def start_session(self, session: Session) -> str:
        """Return the opening system message for a new session."""
        lang = _get_language(session.language_code)
        greeting = lang.stage_question("STAGE_1_GREETING")
        await self._save_turn(
            session_id=session.id,
            role="system",
            text=greeting,
            stage="STAGE_1_GREETING",
            turn_number=1,
        )
        return greeting

    async def process_turn(
        self,
        session: Session,
        user_text: str,
        is_voice: bool = False,
        corrected_text: Optional[str] = None,
    ) -> dict:
        """
        Process one user turn. Returns dict with:
          - system_reply: str
          - next_stage: str
          - report_fields: dict of extracted/updated fields
        """
        lang = _get_language(session.language_code)
        effective_text = corrected_text if corrected_text is not None else user_text
        current_stage = session.stage

        # Count existing turns
        result = await self.db.execute(
            select(ConversationTurn)
            .where(ConversationTurn.session_id == session.id)
            .order_by(ConversationTurn.turn_number.desc())
            .limit(1)
        )
        last_turn = result.scalar_one_or_none()
        next_turn_number = (last_turn.turn_number + 1) if last_turn else 1

        # Save user turn
        await self._save_turn(
            session_id=session.id,
            role="user",
            text=effective_text,
            stage=current_stage,
            turn_number=next_turn_number,
            is_voice=is_voice,
            raw_text=user_text,
            corrected_text=effective_text,
        )

        # Get or create report
        report = await self._get_or_create_report(session.id)

        # Extract entities from user text
        existing_fields = self._report_to_fields(report)
        extracted = self.extractor.extract(effective_text, existing_fields)

        # Stage-specific handling
        next_stage, report_update = await self._handle_stage(
            session, report, current_stage, effective_text, extracted
        )

        self._merge_extracted(report_update, extracted)

        # Update report
        if report_update:
            for k, v in report_update.items():
                if v is not None and (getattr(report, k, None) is None or k in {"village", "farm_location_text"}):
                    setattr(report, k, v)
            self.db.add(report)

        # Advance stage
        session.stage = next_stage
        session.updated_at = datetime.utcnow()
        self.db.add(session)
        # Generate system reply
        system_reply = await self._generate_reply(
            session.language_code, lang, next_stage, report, extracted, effective_text, current_stage
        )

        # Save system reply turn
        await self._save_turn(
            session_id=session.id,
            role="system",
            text=system_reply,
            stage=next_stage,
            turn_number=next_turn_number + 1,
        )
        await self.db.commit()

        return {
            "system_reply": system_reply,
            "next_stage": next_stage,
            "report_fields": report_update or {},
        }

    async def _handle_stage(
        self,
        session: Session,
        report: CropReport,
        stage: str,
        text: str,
        extracted: ExtractedFields,
    ) -> tuple[str, dict]:
        """
        Stage-specific field extraction and validation.
        Returns (next_stage, fields_to_update).
        Never invents data. Missing = None.
        """
        update = {}
        is_skip = any(w in text.lower() for w in SKIP_WORDS)

        if stage == "STAGE_1_GREETING":
            # Just greeting — advance to name
            return "STAGE_2_NAME", {}

        elif stage == "STAGE_2_NAME":
            name = self.extractor.extract_name(text) if not is_skip else None
            if name:
                update["farmer_name"] = name
                return "STAGE_3_LOCATION", update
            return stage, update

        elif stage == "STAGE_3_LOCATION":
            village = self.extractor.extract_village(text)
            district, state = self.extractor.extract_location(text) if not is_skip else (None, None)
            if village:
                update["village"] = village
            if district:
                update["district"] = district
            if state:
                update["state"] = state
            # Store raw text as farm_location_text if nothing structured extracted
            if not village and not district and not is_skip:
                update["farm_location_text"] = text
            if district or report.district:
                return "STAGE_4_CROP", update
            return stage, update

        elif stage == "STAGE_4_CROP":
            crop = extracted.crop_type
            if crop:
                update["crop_type"] = crop
            elif not is_skip:
                update["crop_type"] = text.strip()[:255]  # Accept raw text if not parseable
            if update.get("crop_type") or report.crop_type:
                return "STAGE_5_INCIDENT", update
            return stage, update

        elif stage == "STAGE_5_INCIDENT":
            incident = extracted.incident_type
            if incident:
                update["incident_type"] = incident
                update["incident_description"] = text.strip()
            elif not is_skip:
                update["incident_type"] = text.strip()[:255]
                update["incident_description"] = text.strip()
            if update.get("incident_type") or report.incident_type:
                return "STAGE_6_DATE", update
            return stage, update

        elif stage == "STAGE_6_DATE":
            d = extracted.incident_date
            if d:
                update["incident_date"] = d
            # Even if date not parseable, store raw text in description
            if not is_skip and not d:
                note = f"नुकसान की तारीख (दर्ज पाठ): {text.strip()}" if lang.code == "hi" else f"నష్టం తేదీ (నమోదైన పాఠ్యం): {text.strip()}"
                update["additional_notes"] = note
            if d or report.incident_date:
                return "STAGE_7_AREA", update
            return stage, update

        elif stage == "STAGE_7_AREA":
            area = extracted.affected_area_acres
            pct = extracted.loss_percentage
            if area:
                update["affected_area_acres"] = area
            if pct:
                update["loss_percentage"] = pct
            if not is_skip and not area:
                update["loss_description"] = text.strip()
            return "STAGE_8_EVIDENCE", update

        elif stage == "STAGE_8_EVIDENCE":
            # Evidence is uploaded separately; here we just note intent
            if not is_skip:
                update["additional_notes"] = f"ఆధారాలు: {text.strip()}"
            return "STAGE_9_CONFIRM", update

        elif stage == "STAGE_9_CONFIRM":
            # Only the report confirmation endpoint can confirm after review.
            return "STAGE_9_CONFIRM", {}

        return _next_stage(stage), {}

    async def _generate_reply(
        self,
        language_code: str,
        lang,
        next_stage: str,
        report: CropReport,
        extracted: ExtractedFields,
        user_text: str = "",
        current_stage: str = "",
    ) -> str:
        """Generate the system's next question or completion message."""
        if next_stage == "STAGE_9_CONFIRM":
            # Build readback
            return self._build_readback(lang, report)

        default_question = lang.stage_question(next_stage)

        # Contextual follow-up question via optional Gemini integration
        if self.gemini_service.is_configured and next_stage not in ("STAGE_1_GREETING", "COMPLETE"):
            try:
                gemini_item = await self.gemini_service.suggest_follow_up(
                    language_code=language_code,
                    farmer_text=user_text,
                    report=report,
                    current_stage=current_stage,
                )
                if gemini_item and gemini_item.question:
                    logger.info("Using Gemini contextual follow-up for field '%s'", gemini_item.field)
                    return gemini_item.question
            except Exception as err:
                logger.warning("Gemini follow-up fallback triggered: %s", type(err).__name__)

        return default_question

    def _build_readback(self, lang, report: CropReport) -> str:
        """Build a readback in the selected session language."""
        from app.languages.hi.report_template import FIELD_LABELS as HI_LABELS
        from app.languages.te.report_template import FIELD_LABELS as TE_LABELS
        field_labels = HI_LABELS if lang.code == "hi" else TE_LABELS
        lines = [lang.prompts().confirm_readback, ""]
        field_order = [
            ("farmer_name", report.farmer_name),
            ("district", report.district),
            ("village", report.village),
            ("crop_type", report.crop_type),
            ("incident_type", report.incident_type),
            ("incident_date", str(report.incident_date) if report.incident_date else None),
            ("affected_area_acres", (f"{report.affected_area_acres} एकड़" if lang.code == "hi" else f"{report.affected_area_acres} ఎకరాలు") if report.affected_area_acres else None),
            ("loss_percentage", f"{report.loss_percentage}%" if report.loss_percentage else None),
        ]
        for field, value in field_order:
            if value:
                label = field_labels.get(field, {}).get(lang.code, field)
                lines.append(f"• {label}: {value}")

        lines.append("")
        lines.append(lang.prompts().skip_instruction)
        return "\n".join(lines)

    @staticmethod
    def _merge_extracted(update: dict, extracted: ExtractedFields) -> None:
        """Merge only values explicitly detected in the farmer's submitted text."""
        for field_name in (
            "state", "district", "crop_type", "incident_type", "incident_date",
            "affected_area_acres", "loss_percentage",
        ):
            value = getattr(extracted, field_name, None)
            if value is not None:
                update.setdefault(field_name, value)
        village = extracted.village
        if village:
            update.setdefault("village", village)

    @staticmethod
    def _report_to_fields(report: CropReport) -> ExtractedFields:
        return ExtractedFields(
            farmer_name=report.farmer_name,
            state=report.state,
            district=report.district,
            village=report.village,
            crop_type=report.crop_type,
            incident_type=report.incident_type,
            incident_date=report.incident_date,
            affected_area_acres=float(report.affected_area_acres) if report.affected_area_acres else None,
            loss_percentage=float(report.loss_percentage) if report.loss_percentage else None,
        )

    async def _get_or_create_report(self, session_id: str) -> CropReport:
        result = await self.db.execute(
            select(CropReport).where(CropReport.session_id == session_id)
        )
        report = result.scalar_one_or_none()
        if not report:
            import uuid
            report = CropReport(id=str(uuid.uuid4()), session_id=session_id)
            self.db.add(report)
            await self.db.flush()
        return report

    async def _save_turn(
        self,
        session_id: str,
        role: str,
        text: str,
        stage: str,
        turn_number: int,
        is_voice: bool = False,
        raw_text: Optional[str] = None,
        corrected_text: Optional[str] = None,
    ) -> ConversationTurn:
        turn = ConversationTurn(
            session_id=session_id,
            turn_number=turn_number,
            role=role,
            raw_text=raw_text if raw_text is not None else text,
            corrected_text=corrected_text if role == "user" else None,
            stage=stage,
            is_voice=is_voice,
        )
        self.db.add(turn)
        return turn
