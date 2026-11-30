"""
BhimaVaani — ClaimReady Engine.
Deterministic rule-based completeness checker.

IMPORTANT INVARIANTS:
  - is_claimready = True means ALL required fields are present.
  - is_claimready = True NEVER implies insurance eligibility, approval, or compensation.
  - This engine must never be replaced by or supplemented with AI for its core validation logic.
"""
from datetime import datetime
from typing import Optional

from app.models import ClaimReadyCheck, CropReport


# Field definitions use the selected farmer language plus English.
REQUIRED_FIELDS = [
    {
        "field": "farmer_name",
        "label_en": "Farmer Name",
        "label_te": "రైతు పేరు",
        "label_hi": "किसान का नाम",
    },
    {
        "field": "district",
        "label_en": "District",
        "label_te": "జిల్లా",
        "label_hi": "ज़िला",
    },
    {
        "field": "crop_type",
        "label_en": "Crop Type",
        "label_te": "పంట రకం",
        "label_hi": "फसल",
    },
    {
        "field": "incident_type",
        "label_en": "Incident Type",
        "label_te": "నష్ట కారణం",
        "label_hi": "नुकसान का कारण",
    },
    {
        "field": "incident_date",
        "label_en": "Date of Incident",
        "label_te": "నష్టం తేదీ",
        "label_hi": "नुकसान की तारीख",
    },
]

RECOMMENDED_FIELDS = [
    {
        "field": "village",
        "label_en": "Village",
        "label_te": "గ్రామం",
        "label_hi": "गाँव",
    },
    {
        "field": "state",
        "label_en": "State",
        "label_te": "రాష్ట్రం",
        "label_hi": "राज्य",
    },
    {
        "field": "affected_area_acres",
        "label_en": "Affected Area (Acres)",
        "label_te": "నష్టపడిన విస్తీర్ణం",
        "label_hi": "प्रभावित क्षेत्र (एकड़)",
    },
    {
        "field": "loss_percentage",
        "label_en": "Loss Percentage",
        "label_te": "నష్టం శాతం",
        "label_hi": "नुकसान प्रतिशत",
    },
    {
        "field": "loss_description",
        "label_en": "Nature of Loss",
        "label_te": "నష్టం స్వభావం",
        "label_hi": "नुकसान का स्वरूप",
    },
]


class ClaimReadyService:
    """
    Evaluates report completeness.
    Score = (required fields present / total required) × 100.
    """

    def evaluate(self, report: CropReport) -> ClaimReadyCheck:
        missing_required = []
        missing_recommended = []

        for fd in REQUIRED_FIELDS:
            value = getattr(report, fd["field"], None)
            if not self._has_value(value):
                missing_required.append({
                    "field": fd["field"],
                    "label_en": fd["label_en"],
                    "label_te": fd["label_te"],
                    "label_hi": fd["label_hi"],
                    "importance": "required",
                })

        for fd in RECOMMENDED_FIELDS:
            value = getattr(report, fd["field"], None)
            if not self._has_value(value):
                missing_recommended.append({
                    "field": fd["field"],
                    "label_en": fd["label_en"],
                    "label_te": fd["label_te"],
                    "label_hi": fd["label_hi"],
                    "importance": "recommended",
                })

        required_present = len(REQUIRED_FIELDS) - len(missing_required)
        score_pct = (required_present / len(REQUIRED_FIELDS)) * 100 if REQUIRED_FIELDS else 0.0
        is_claimready = len(missing_required) == 0

        check = ClaimReadyCheck(
            session_id=report.session_id,
            checked_at=datetime.utcnow(),
            score_pct=round(score_pct, 2),
            is_claimready=is_claimready,
            missing_required=missing_required,
            missing_recommended=missing_recommended,
        )
        return check

    @staticmethod
    def _has_value(v) -> bool:
        if v is None:
            return False
        if isinstance(v, str) and v.strip() == "":
            return False
        return True

    def build_response(self, check: ClaimReadyCheck, session_id: str, language_code: str = "te") -> dict:
        """Build the API response dict. Always includes disclaimer."""
        return {
            "session_id": session_id,
            "score_pct": float(check.score_pct),
            "is_claimready": check.is_claimready,
            "missing_required": check.missing_required or [],
            "missing_recommended": check.missing_recommended or [],
            "checked_at": check.checked_at.isoformat(),
            # These are ALWAYS False — this product never makes these determinations
            "is_insurance_eligible": False,
            "is_claim_approved": False,
            "is_damage_verified": False,
            "disclaimer": (
                "यह रिपोर्ट किसान द्वारा दी गई जानकारी पर आधारित है। यह बीमा पात्रता या मुआवज़े की गारंटी नहीं है।"
                if language_code == "hi" else
                "ఈ నివేదిక రైతు అందించిన సమాచారం ఆధారంగా తయారు చేయబడింది. "
                "ఇది అధికారిక బీమా అర్హత లేదా పరిహారం హామీ కాదు."
            ),
        }
