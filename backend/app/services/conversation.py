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
GREETING_ONLY_WORDS = {"hello", "hi", "namaste", "హలో", "నమస్కారం", "नमस्ते", "हेलो"}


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


def _is_skip_response(text: str) -> bool:
    normalized = text.lower()
    for punctuation in ".,!?।":
        normalized = normalized.replace(punctuation, " ")
    padded_text = f" {normalized.strip()} "
    return any(f" {word} " in padded_text for word in SKIP_WORDS)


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

        # Extract entities from user text across all fields
        existing_fields = self._report_to_fields(report)
        extracted = self.extractor.extract(effective_text, existing_fields)

        # Stage-specific handling + story-level extraction on every turn
        next_stage, report_update = await self._handle_stage(
            session, report, current_stage, effective_text, extracted, is_initial_turn=(next_turn_number <= 2)
        )

        # Merge newly extracted fields (don't overwrite explicit stage updates)
        self._merge_extracted(report_update, extracted)

        # Update report: apply explicit stage updates (supports corrections) and fill missing fields
        if report_update:
            for k, v in report_update.items():
                if v is not None:
                    setattr(report, k, v)
            self.db.add(report)

        # Dynamically jump to the next genuinely missing required field (never re-ask answered fields)
        next_stage = self._next_missing_stage(report, current_stage, next_stage)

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
        is_initial_turn: bool = False,
    ) -> tuple[str, dict]:
        """
        Stage-specific + story-level field extraction and validation.
        Returns (proposed_next_stage, fields_to_update).
        Never invents data. Missing = None.
        """
        update = {}
        clean_text = text.strip()
        lower_text = clean_text.lower()
        is_skip = _is_skip_response(clean_text)
        is_pure_greeting = lower_text.strip(".!?,। ") in GREETING_ONLY_WORDS

        # Always check for explicit name & location cues in multi-sentence stories
        story_name = self.extractor.extract_name_from_story(clean_text)
        if story_name:
            update["farmer_name"] = story_name
        story_village = self.extractor.extract_village(clean_text)
        if story_village:
            update["village"] = story_village
        story_dist, story_state = self.extractor.extract_location(clean_text) if not is_skip else (None, None)
        if story_dist:
            update["district"] = story_dist
        if story_state:
            update["state"] = story_state

        # Preserve farmer's original descriptive story wording as incident_description
        if is_initial_turn and not is_pure_greeting and not is_skip and len(clean_text) >= 15:
            if not report.incident_description:
                update["incident_description"] = clean_text

        if stage == "STAGE_1_GREETING":
            return "STAGE_2_NAME", update

        elif stage == "STAGE_2_NAME":
            if is_pure_greeting or is_skip:
                return stage, update
            # On the opening story turn, avoid treating a multi-field story without an explicit name cue as a name
            is_multi_field_story = is_initial_turn and bool(
                extracted.crop_type or extracted.incident_type or extracted.affected_area_acres or story_dist
            )
            if not update.get("farmer_name") and not is_multi_field_story:
                name = self.extractor.extract_name(clean_text)
                if name:
                    update["farmer_name"] = name
            return "STAGE_3_LOCATION", update

        elif stage == "STAGE_3_LOCATION":
            if not is_skip and not update.get("district"):
                # Accept direct district text if user replied with an unfamiliar district name
                if len(clean_text) <= 80:
                    update["district"] = clean_text[:100]
                else:
                    update["farm_location_text"] = clean_text
            return "STAGE_4_CROP", update

        elif stage == "STAGE_4_CROP":
            crop = extracted.crop_type
            if crop:
                update["crop_type"] = crop
            elif not is_skip:
                update["crop_type"] = clean_text[:255]
            return "STAGE_5_INCIDENT", update

        elif stage == "STAGE_5_INCIDENT":
            incident = extracted.incident_type
            if incident:
                update["incident_type"] = incident
                update["incident_description"] = clean_text
            elif not is_skip:
                update["incident_type"] = clean_text[:255]
                update["incident_description"] = clean_text
            return "STAGE_6_DATE", update

        elif stage == "STAGE_6_DATE":
            d = extracted.incident_date
            if d:
                update["incident_date"] = d
                return "STAGE_7_AREA", update
            if not is_skip:
                note = (
                    f"नुकसान की तारीख (दर्ज पाठ): {clean_text}"
                    if session.language_code == "hi"
                    else f"నష్టం తేదీ (నమోదైన పాఠ్యం): {clean_text}"
                )
                update["additional_notes"] = note
            if report.incident_date:
                return "STAGE_7_AREA", update
            return stage, update

        elif stage == "STAGE_7_AREA":
            area = extracted.affected_area_acres
            pct = extracted.loss_percentage
            if area is not None:
                update["affected_area_acres"] = area
            if pct is not None:
                update["loss_percentage"] = pct
            if not is_skip and area is None:
                update["loss_description"] = clean_text
            return "STAGE_8_EVIDENCE", update

        elif stage == "STAGE_8_EVIDENCE":
            if not is_skip:
                update["additional_notes"] = (
                    f"साक्ष्य: {clean_text}" if session.language_code == "hi" else f"ఆధారాలు: {clean_text}"
                )
            return "STAGE_9_CONFIRM", update

        elif stage == "STAGE_9_CONFIRM":
            return "STAGE_9_CONFIRM", update

        return _next_stage(stage), update

    @staticmethod
    def _next_missing_stage(report: CropReport, current_stage: str, proposed_stage: str) -> str:
        """
        Determine the next stage dynamically from the 7 ClaimReady required fields.
        Never re-asks already populated fields.
        """
        if proposed_stage == "STAGE_9_CONFIRM" or current_stage == "STAGE_9_CONFIRM":
            # Verify all required fields are actually present before confirm
            pass

        if current_stage == "STAGE_6_DATE" and proposed_stage == "STAGE_6_DATE":
            # Unparseable date clarification requested
            return "STAGE_6_DATE"

        if not report.farmer_name:
            return "STAGE_2_NAME"
        if not report.district:
            return "STAGE_3_LOCATION"
        if not report.crop_type:
            return "STAGE_4_CROP"
        if not report.incident_type:
            return "STAGE_5_INCIDENT"
        if not report.incident_date:
            return "STAGE_6_DATE"
        if report.affected_area_acres is None:
            return "STAGE_7_AREA"
        if not (report.loss_description or report.incident_description):
            return "STAGE_5_INCIDENT"

        # All 7 core required fields are complete!
        if current_stage == "STAGE_8_EVIDENCE" or proposed_stage == "STAGE_9_CONFIRM":
            return "STAGE_9_CONFIRM"
        return "STAGE_8_EVIDENCE"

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
            "affected_area_acres", "loss_percentage", "mandal", "mobile_number",
            "survey_number", "crop_season", "crop_growth_stage", "incident_time",
            "incident_cause", "pmfby_enrolled", "insurance_company",
            "insurance_policy_number", "insured_crop_season", "insured_crop",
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
