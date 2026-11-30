"""
BhimaVaani — Google Gemini Contextual Follow-Up Question Service.
Suggests relevant follow-up questions based on the farmer's actual answers,
missing report fields, and ambiguous details.
Strictly returns structured JSON validated by Pydantic.
If GEMINI_API_KEY is absent or fails, falls back to deterministic logic without interruption.
"""
import json
import logging
import re
from typing import Optional

import httpx

from app.config import get_settings
from app.models import CropReport
from app.schemas import GeminiFollowUpResponse, FollowUpQuestionItem, VALID_FOLLOW_UP_FIELDS

logger = logging.getLogger(__name__)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiFollowUpService:
    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self.api_key = (self.settings.gemini_api_key or "").strip()
        self.model = (self.settings.gemini_model or "gemini-2.0-flash").strip()

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key)

    async def suggest_follow_up(
        self,
        language_code: str,
        farmer_text: str,
        report: CropReport,
        current_stage: str,
        client: Optional[httpx.AsyncClient] = None,
    ) -> Optional[FollowUpQuestionItem]:
        """
        Suggest one relevant follow-up question in the farmer's language.
        Returns FollowUpQuestionItem if successful and relevant, else None.
        Never raises exceptions; gracefully degrades to None on any error.
        """
        if not self.is_configured:
            return None

        if language_code not in ("hi", "te"):
            logger.warning("Gemini follow-up skipped: unsupported language %s", language_code)
            return None

        # Determine currently populated fields vs missing fields
        populated = {}
        missing = []
        for field in VALID_FOLLOW_UP_FIELDS:
            val = getattr(report, field, None)
            if val is not None and str(val).strip():
                populated[field] = str(val)
            else:
                missing.append(field)

        # If no missing fields, no follow-up question needed
        if not missing:
            return None

        lang_name = "Hindi (हिन्दी)" if language_code == "hi" else "Telugu (తెలుగు)"
        lang_instruction = (
            "All questions MUST be written in natural, clear Hindi (Devanagari script)."
            if language_code == "hi"
            else "All questions MUST be written in natural, respectful Telugu (తెలుగు script)."
        )

        prompt = (
            f"You are BhimaVaani Mitra, a respectful voice assistant for Indian farmers reporting crop loss.\n"
            f"Farmer's selected language: {lang_name}.\n"
            f"{lang_instruction}\n\n"
            f"Current conversation stage: {current_stage}\n"
            f"Farmer's latest statement: \"{farmer_text}\"\n"
            f"Already collected information: {json.dumps(populated, ensure_ascii=False)}\n"
            f"Missing required fields: {json.dumps(missing, ensure_ascii=False)}\n\n"
            f"CRITICAL SAFETY & SCOPE RULES:\n"
            f"1. Suggest at most 1 or 2 relevant follow-up questions from the missing fields list only: {list(missing)}.\n"
            f"2. Never ask about a field that is already answered: {list(populated.keys())}.\n"
            f"3. Never invent farmer details, farm numbers, or survey information.\n"
            f"4. Never decide or promise insurance compensation, claim eligibility, or official damage verification.\n"
            f"5. Never claim government submission or authority approval.\n"
            f"6. Return ONLY a single raw JSON object matching this exact schema, with no markdown code blocks:\n"
            f'{{"follow_up_questions": [{{"field": "field_name", "question": "Question in {lang_name}", "reason": "Brief reason"}}]}}\n'
        )

        url = f"{GEMINI_API_BASE}/{self.model}:generateContent?key={self.api_key}"
        payload = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": prompt}],
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 400,
                "responseMimeType": "application/json",
            },
        }

        try:
            close_client = False
            if client is None:
                client = httpx.AsyncClient(timeout=5.0)
                close_client = True

            try:
                response = await client.post(url, json=payload)
            finally:
                if close_client:
                    await client.aclose()

            if response.status_code != 200:
                logger.warning(
                    "Gemini API returned status code %d for model %s",
                    response.status_code,
                    self.model,
                )
                return None

            data = response.json()
            candidates = data.get("candidates", [])
            if not candidates:
                return None

            content_parts = candidates[0].get("content", {}).get("parts", [])
            if not content_parts or "text" not in content_parts[0]:
                return None

            raw_text = content_parts[0]["text"].strip()
            # Clean possible markdown wrapping if returned
            if raw_text.startswith("```"):
                raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
                raw_text = re.sub(r"\s*```$", "", raw_text)

            validated = GeminiFollowUpResponse.model_validate_json(raw_text)
            for item in validated.follow_up_questions:
                # Ensure the field is genuinely missing and in allowed fields
                if item.field in missing and item.field in VALID_FOLLOW_UP_FIELDS:
                    return item

            return None

        except Exception as err:
            logger.warning("Gemini follow-up generation failed: %s", type(err).__name__)
            return None
