"""
BhimaVaani — ClaimReady Engine.
Deterministic rule-based completeness checker.

IMPORTANT INVARIANTS:
  - is_claimready = True means ALL core required documentation fields are present.
  - is_claimready = True NEVER implies insurance eligibility, damage verification, or claim approval.
  - This engine must never be replaced by or supplemented with AI for its core validation logic.
"""
from datetime import datetime
from typing import Optional

from app.models import ClaimReadyCheck, CropReport


# Core required documentation fields (7 fields).
# Every field here is essential for a meaningful crop-loss incident report.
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
    {
        "field": "affected_area_acres",
        "label_en": "Affected Area (Acres)",
        "label_te": "నష్టపడిన విస్తీర్ణం (ఎకరాలు)",
        "label_hi": "प्रभावित क्षेत्र (एकड़)",
    },
    {
        "field": "loss_description",
        "label_en": "Nature / Description of Observed Loss",
        "label_te": "నష్టం వివరణ",
        "label_hi": "नुकसान का विवरण",
    },
]

# Supplementary / farmer-estimated fields (never block completeness if unknown).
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
        "field": "loss_percentage",
        "label_en": "Estimated Loss Percentage",
        "label_te": "అంచనా నష్టం శాతం",
        "label_hi": "अनुमानित नुकसान प्रतिशत",
    },
    {
        "field": "crop_variety",
        "label_en": "Crop Variety",
        "label_te": "పంట రకం (వెరైటీ)",
        "label_hi": "फसल की किस्म",
    },
    {
        "field": "mandal",
        "label_en": "Mandal / Block",
        "label_te": "మండలం",
        "label_hi": "मंडल / ब्लॉक",
    },
    {
        "field": "mobile_number",
        "label_en": "Mobile Number",
        "label_te": "మొబైల్ నంబర్",
        "label_hi": "मोबाइल नंबर",
    },
    {
        "field": "crop_season",
        "label_en": "Crop Season",
        "label_te": "పంట సీజన్",
        "label_hi": "फसल का मौसम",
    },
    {
        "field": "incident_cause",
        "label_en": "Cause of Damage",
        "label_te": "నష్టానికి కారణం",
        "label_hi": "नुकसान की वजह",
    },
]

# Conditional fields (PMFBY insurance details depend on pmfby_enrolled == "yes").
CONDITIONAL_FIELDS = [
    {
        "field": "pmfby_enrolled",
        "label_en": "PMFBY Enrollment Status",
        "label_te": "PMFBY బీమా స్థితి",
        "label_hi": "PMFBY बीमा स्थिति",
        "condition": "Always ask/confirm if known; never blocks basic report",
    },
    {
        "field": "insurance_company",
        "label_en": "Insurance Company",
        "label_te": "బీమా సంస్థ",
        "label_hi": "बीमा कंपनी",
        "condition": "pmfby_enrolled == 'yes'",
    },
    {
        "field": "insurance_policy_number",
        "label_en": "Policy / Application Number",
        "label_te": "పాలసీ / దరఖాస్తు నంబర్",
        "label_hi": "पॉलिसी / आवेदन संख्या",
        "condition": "pmfby_enrolled == 'yes'",
    },
    {
        "field": "insured_crop_season",
        "label_en": "Insured Crop Season",
        "label_te": "బీమా పంట సీజన్",
        "label_hi": "बीमित फसल मौसम",
        "condition": "pmfby_enrolled == 'yes'",
    },
    {
        "field": "insured_crop",
        "label_en": "Insured Crop",
        "label_te": "బీమా చేసిన పంట",
        "label_hi": "बीमित फसल",
        "condition": "pmfby_enrolled == 'yes'",
    },
    {
        "field": "sum_insured",
        "label_en": "Sum Insured",
        "label_te": "బీమా మొత్తం",
        "label_hi": "बीमित राशि",
        "condition": "pmfby_enrolled == 'yes'",
    },
]

# Optional fields (helpful context; Patwari/VRO details are always optional).
OPTIONAL_FIELDS = [
    {"field": "address", "label_en": "Address", "label_te": "చిరునామా", "label_hi": "पता"},
    {"field": "farm_location_text", "label_en": "Farm Location", "label_te": "పొలం వివరాలు", "label_hi": "खेत का स्थान"},
    {"field": "survey_number", "label_en": "Survey Number", "label_te": "సర్వే నంబర్", "label_hi": "खसरा / सर्वे नंबर"},
    {"field": "land_area_acres", "label_en": "Total Land Area (Acres)", "label_te": "మొత్తం భూమి విస్తీర్ణం", "label_hi": "कुल भूमि (एकड़)"},
    {"field": "ownership_status", "label_en": "Ownership / Cultivation Status", "label_te": "యాజమాన్య / సాగు స్థితి", "label_hi": "स्वामित्व / खेती की स्थिति"},
    {"field": "sowing_date", "label_en": "Sowing / Transplanting Date", "label_te": "విత్తిన / నాటిన తేదీ", "label_hi": "बुवाई / रोपाई की तारीख"},
    {"field": "crop_growth_stage", "label_en": "Crop Growth Stage", "label_te": "పంట దశ", "label_hi": "फसल की अवस्था"},
    {"field": "incident_time", "label_en": "Approximate Incident Time", "label_te": "సంఘటన సమయం", "label_hi": "अनुमानित समय"},
    {"field": "estimated_affected_quantity", "label_en": "Estimated Affected Crop Quantity", "label_te": "నష్టపోయిన పంట పరిమాణం", "label_hi": "प्रभावित उपज अनुमान"},
    {"field": "farmer_loss_estimate", "label_en": "Farmer's Loss Estimate", "label_te": "రైతు నష్ట అంచనా", "label_hi": "किसान का नुकसान अनुमान"},
    {"field": "patwari_name", "label_en": "Patwari / VRO Name", "label_te": "పట్వారీ / VRO పేరు", "label_hi": "पटवारी / VRO का नाम"},
    {"field": "patwari_contact", "label_en": "Patwari / VRO Contact", "label_te": "పట్వారీ / VRO ఫోన్", "label_hi": "पटवारी / VRO संपर्क"},
    {"field": "revenue_circle", "label_en": "Revenue Circle", "label_te": "రెవెన్యూ సర్కిల్", "label_hi": "राजस्व मंडल"},
    {"field": "witnesses", "label_en": "Witnesses", "label_te": "సాక్షులు", "label_hi": "गवाह"},
    {"field": "local_authority_info", "label_en": "Other Local Authority Info", "label_te": "ఇతర స్థానిక అధికారి వివరాలు", "label_hi": "अन्य स्थानीय अधिकारी जानकारी"},
    {"field": "additional_notes", "label_en": "Additional Observations", "label_te": "అదనపు గమనికలు", "label_hi": "अतिरिक्त जानकारी"},
]


class ClaimReadyService:
    """
    Evaluates report documentation completeness.
    Score = (required fields present / total required) × 100.
    """

    def evaluate(self, report: CropReport) -> ClaimReadyCheck:
        missing_required = []
        missing_recommended = []

        for fd in REQUIRED_FIELDS:
            field_name = fd["field"]
            if field_name == "loss_description":
                has_val = self._has_value(getattr(report, "loss_description", None)) or self._has_value(
                    getattr(report, "incident_description", None)
                )
            else:
                has_val = self._has_value(getattr(report, field_name, None))

            if not has_val:
                missing_required.append({
                    "field": field_name,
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
    def _has_value(value) -> bool:
        if value is None:
            return False
        if isinstance(value, str) and not value.strip():
            return False
        return True

    def build_response(self, check: ClaimReadyCheck, session_id: str, language_code: str = "te") -> dict:
        if language_code == "hi":
            disclaimer = (
                "यह रिपोर्ट किसान द्वारा दी गई जानकारी की पूर्णता दिखाती है। "
                "पूर्णता का अर्थ बीमा पात्रता, सरकारी सत्यापन या दावा स्वीकृति नहीं है।"
            )
        else:
            disclaimer = (
                "ఈ నివేదిక రైతు అందించిన సమాచారం యొక్క సమగ్రతను మాత్రమే చూపుతుంది. "
                "సమగ్రత అంటే బీమా అర్హత, ప్రభుత్వ ధృవీకరణ లేదా క్లెయిమ్ ఆమోదం కాదు."
            )
        return {
            "session_id": session_id,
            "score_pct": float(check.score_pct),
            "is_claimready": check.is_claimready,
            "missing_required": check.missing_required or [],
            "missing_recommended": check.missing_recommended or [],
            "checked_at": check.checked_at,
            # Business invariants — NEVER True
            "is_insurance_eligible": False,
            "is_claim_approved": False,
            "is_damage_verified": False,
            "disclaimer": disclaimer,
        }

    def classify_fields(self, report: CropReport) -> dict:
        """Return 4-tier classification (required, recommended, conditional, optional) with status."""
        enrolled = (getattr(report, "pmfby_enrolled", None) or "").strip().lower()
        result = {"required": [], "recommended": [], "conditional": [], "optional": []}

        for fd in REQUIRED_FIELDS:
            fname = fd["field"]
            if fname == "loss_description":
                present = self._has_value(getattr(report, "loss_description", None)) or self._has_value(
                    getattr(report, "incident_description", None)
                )
            else:
                present = self._has_value(getattr(report, fname, None))
            result["required"].append({**fd, "importance": "required", "present": present})

        for fd in RECOMMENDED_FIELDS:
            present = self._has_value(getattr(report, fd["field"], None))
            result["recommended"].append({**fd, "importance": "recommended", "present": present})

        for fd in CONDITIONAL_FIELDS:
            fname = fd["field"]
            applicable = True if fname == "pmfby_enrolled" else enrolled == "yes"
            present = self._has_value(getattr(report, fname, None))
            result["conditional"].append({
                **fd,
                "importance": "conditional",
                "applicable": applicable,
                "present": present,
            })

        for fd in OPTIONAL_FIELDS:
            present = self._has_value(getattr(report, fd["field"], None))
            result["optional"].append({**fd, "importance": "optional", "present": present})

        return result
