"""
BhimaVaani — Standalone ClaimReady logic tests (no SQLAlchemy required).
Tests the pure business logic without any ORM dependency.
"""
import sys
import os
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


# ─── Inline ClaimReady logic (mirror of claimready.py without SQLAlchemy) ───

REQUIRED_FIELDS = [
    {"field": "farmer_name",    "label_en": "Farmer Name",       "label_te": "రైతు పేరు"},
    {"field": "district",       "label_en": "District",          "label_te": "జిల్లా"},
    {"field": "crop_type",      "label_en": "Crop Type",         "label_te": "పంట రకం"},
    {"field": "incident_type",  "label_en": "Incident Type",     "label_te": "నష్ట కారణం"},
    {"field": "incident_date",  "label_en": "Date of Incident",  "label_te": "నష్టం తేదీ"},
]

RECOMMENDED_FIELDS = [
    {"field": "village",             "label_en": "Village",             "label_te": "గ్రామం"},
    {"field": "state",               "label_en": "State",               "label_te": "రాష్ట్రం"},
    {"field": "affected_area_acres", "label_en": "Affected Area",       "label_te": "నష్టపడిన విస్తీర్ణం"},
    {"field": "loss_percentage",     "label_en": "Loss Percentage",     "label_te": "నష్టం శాతం"},
    {"field": "loss_description",    "label_en": "Nature of Loss",      "label_te": "నష్టం స్వభావం"},
]


def _has_value(v) -> bool:
    if v is None:
        return False
    if isinstance(v, str) and v.strip() == "":
        return False
    return True


def evaluate_claimready(report_dict: dict) -> dict:
    """Pure function: evaluate completeness. Returns result dict."""
    missing_required = []
    missing_recommended = []

    for fd in REQUIRED_FIELDS:
        if not _has_value(report_dict.get(fd["field"])):
            missing_required.append({**fd, "importance": "required"})

    for fd in RECOMMENDED_FIELDS:
        if not _has_value(report_dict.get(fd["field"])):
            missing_recommended.append({**fd, "importance": "recommended"})

    required_present = len(REQUIRED_FIELDS) - len(missing_required)
    score_pct = round((required_present / len(REQUIRED_FIELDS)) * 100, 2)
    is_claimready = len(missing_required) == 0

    return {
        "score_pct": score_pct,
        "is_claimready": is_claimready,
        "missing_required": missing_required,
        "missing_recommended": missing_recommended,
        # INVARIANTS — ALWAYS FALSE
        "is_insurance_eligible": False,
        "is_claim_approved": False,
        "is_damage_verified": False,
        "disclaimer": (
            "ఈ నివేదిక రైతు అందించిన సమాచారం ఆధారంగా తయారు చేయబడింది. "
            "ఇది అధికారిక బీమా అర్హత లేదా పరిహారం హామీ కాదు."
        ),
    }


# ─── Tests ───────────────────────────────────────────────────────────────────

def test_empty_report_zero_score():
    result = evaluate_claimready({})
    assert result["score_pct"] == 0.0
    assert result["is_claimready"] is False
    assert len(result["missing_required"]) == len(REQUIRED_FIELDS)
    print("✅ test_empty_report_zero_score")


def test_all_required_complete():
    result = evaluate_claimready({
        "farmer_name": "రాఘవేంద్ర రెడ్డి",
        "district": "కృష్ణా",
        "crop_type": "వరి",
        "incident_type": "వరదలు",
        "incident_date": date(2026, 10, 15),
    })
    assert result["score_pct"] == 100.0
    assert result["is_claimready"] is True
    assert result["missing_required"] == []
    print("✅ test_all_required_complete")


def test_partial_required():
    result = evaluate_claimready({
        "farmer_name": "రాఘవేంద్ర",
        "district": "కృష్ణా",
    })
    assert result["score_pct"] < 100.0
    assert result["is_claimready"] is False
    missing = [m["field"] for m in result["missing_required"]]
    assert "crop_type" in missing
    assert "incident_type" in missing
    assert "incident_date" in missing
    print("✅ test_partial_required")


def test_approval_flags_always_false():
    """BUSINESS INVARIANT: These flags must ALWAYS be False. No exceptions."""
    # Even with perfect report
    result = evaluate_claimready({
        "farmer_name": "రాఘవేంద్ర రెడ్డి",
        "district": "కృష్ణా",
        "crop_type": "వరి",
        "incident_type": "వరదలు",
        "incident_date": date(2026, 10, 15),
    })
    assert result["is_insurance_eligible"] is False, "INVARIANT VIOLATED: is_insurance_eligible"
    assert result["is_claim_approved"] is False, "INVARIANT VIOLATED: is_claim_approved"
    assert result["is_damage_verified"] is False, "INVARIANT VIOLATED: is_damage_verified"
    print("✅ test_approval_flags_always_false")


def test_disclaimer_always_present():
    result = evaluate_claimready({})
    assert "disclaimer" in result
    assert len(result["disclaimer"]) > 20
    # Must be in Telugu (contains Telugu Unicode characters)
    assert any('\u0c00' <= c <= '\u0c7f' for c in result["disclaimer"]), \
        "Disclaimer must contain Telugu text"
    print("✅ test_disclaimer_always_present")


def test_whitespace_treated_as_missing():
    result = evaluate_claimready({"farmer_name": "   ", "district": "కృష్ణా"})
    missing = [m["field"] for m in result["missing_required"]]
    assert "farmer_name" in missing
    print("✅ test_whitespace_treated_as_missing")


def test_recommended_missing_does_not_block_claimready():
    result = evaluate_claimready({
        "farmer_name": "రాఘవేంద్ర",
        "district": "కృష్ణా",
        "crop_type": "వరి",
        "incident_type": "వరదలు",
        "incident_date": date(2026, 10, 15),
        # All recommended absent
    })
    assert result["is_claimready"] is True
    assert len(result["missing_recommended"]) > 0
    print("✅ test_recommended_missing_does_not_block_claimready")


def test_score_proportional_to_required_fields():
    total = len(REQUIRED_FIELDS)
    result = evaluate_claimready({
        "farmer_name": "రాఘవేంద్ర",
        "district": "కృష్ణా",
    })
    expected = round((2 / total) * 100, 2)
    assert result["score_pct"] == expected
    print("✅ test_score_proportional_to_required_fields")


def test_missing_fields_have_telugu_labels():
    result = evaluate_claimready({})
    for f in result["missing_required"]:
        assert "label_te" in f
        assert len(f["label_te"]) > 0
        assert any('\u0c00' <= c <= '\u0c7f' for c in f["label_te"]), \
            f"Telugu label missing for field {f['field']}"
    print("✅ test_missing_fields_have_telugu_labels")


def test_none_incident_date_treated_as_missing():
    result = evaluate_claimready({
        "farmer_name": "రాఘవేంద్ర",
        "district": "కృష్ణా",
        "crop_type": "వరి",
        "incident_type": "వరదలు",
        "incident_date": None,
    })
    missing = [m["field"] for m in result["missing_required"]]
    assert "incident_date" in missing
    print("✅ test_none_incident_date_treated_as_missing")


if __name__ == "__main__":
    print("\nBhimaVaani — ClaimReady Unit Tests (no SQLAlchemy)")
    print("=" * 60)
    tests = [
        test_empty_report_zero_score,
        test_all_required_complete,
        test_partial_required,
        test_approval_flags_always_false,
        test_disclaimer_always_present,
        test_whitespace_treated_as_missing,
        test_recommended_missing_does_not_block_claimready,
        test_score_proportional_to_required_fields,
        test_missing_fields_have_telugu_labels,
        test_none_incident_date_treated_as_missing,
    ]
    passed = 0
    failed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except AssertionError as e:
            print(f"  ❌ {t.__name__}: {e}")
            failed += 1
        except Exception as e:
            print(f"  💥 {t.__name__}: {type(e).__name__}: {e}")
            failed += 1

    print(f"\n{'─'*60}")
    print(f"Results: {passed} passed, {failed} failed")
    sys.exit(0 if failed == 0 else 1)
