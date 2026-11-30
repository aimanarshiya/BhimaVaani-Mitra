"""
BhimaVaani — Pure unit tests for extractor and ClaimReady.
These tests have zero external dependencies — they run with vanilla Python.
Run with: python -m pytest tests/test_unit.py -v
"""
import sys
import os
from datetime import date
from dataclasses import dataclass
from typing import Optional

# ─── INLINE MINIMAL EXTRACTOR (copy of logic without SQLAlchemy imports) ──────
# This allows tests to run without SQLAlchemy installed in the sandbox.

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Import the actual modules
from app.services.extractor import EntityExtractor, ExtractedFields


class TestEntityExtractor:
    """Pure unit tests for the entity extractor."""

    def setup_method(self):
        self.e = EntityExtractor()

    # ─── CROP ─────────────────────────────────────────────────────────────

    def test_rice_telugu(self):
        r = self.e.extract("మా వరి పంటలో చాలా నష్టం జరిగింది")
        assert r.crop_type is not None, "Rice should be detected from Telugu text"
        assert "వరి" in r.crop_type

    def test_cotton_telugu(self):
        r = self.e.extract("పత్తి పంటకు తెగులు వచ్చింది")
        assert r.crop_type is not None

    def test_maize_english(self):
        r = self.e.extract("maize crop was damaged by flood")
        assert r.crop_type is not None

    def test_groundnut_telugu(self):
        r = self.e.extract("వేరుశెనగ పంటలో నష్టం")
        assert r.crop_type is not None

    # ─── INCIDENT ─────────────────────────────────────────────────────────

    def test_flood_telugu(self):
        r = self.e.extract("వరదలు వల్ల పంట నాశనమైంది")
        assert r.incident_type is not None
        assert "వరద" in r.incident_type

    def test_pest_telugu(self):
        r = self.e.extract("పురుగులు వల్ల పత్తి పంట నాశనమైంది")
        assert r.incident_type is not None

    def test_hail_telugu(self):
        r = self.e.extract("వడగళ్ళ వర్షం వల్ల మొక్కజొన్న నష్టం")
        assert r.incident_type is not None

    def test_drought_telugu(self):
        r = self.e.extract("కరువు వల్ల పంట ఎండిపోయింది")
        assert r.incident_type is not None

    def test_storm_telugu(self):
        r = self.e.extract("గాలివాన వల్ల నష్టం జరిగింది")
        assert r.incident_type is not None

    # ─── DATE ─────────────────────────────────────────────────────────────

    def test_date_dd_slash_mm_yyyy(self):
        r = self.e.extract("నష్టం 15/10/2026 న జరిగింది")
        assert r.incident_date == date(2026, 10, 15)

    def test_date_dd_dash_mm_yyyy(self):
        r = self.e.extract("15-10-2026 న నష్టం జరిగింది")
        assert r.incident_date == date(2026, 10, 15)

    def test_date_telugu_month(self):
        r = self.e.extract("అక్టోబర్ 15 2026 న వరదలు వచ్చాయి")
        assert r.incident_date is not None
        assert r.incident_date.month == 10

    def test_no_date_returns_none(self):
        r = self.e.extract("వరదలు వల్ల నష్టం జరిగింది")
        assert r.incident_date is None

    # ─── AREA ─────────────────────────────────────────────────────────────

    def test_area_acres_telugu(self):
        r = self.e.extract("5 ఎకరాలు నష్టపోయాయి")
        assert r.affected_area_acres == 5.0

    def test_area_decimal(self):
        r = self.e.extract("2.5 ఎకరాలు నష్టం")
        assert r.affected_area_acres == 2.5

    def test_area_english_acres(self):
        r = self.e.extract("3 acres of rice crop flooded")
        assert r.affected_area_acres == 3.0

    def test_no_area_returns_none(self):
        r = self.e.extract("వరదలు వచ్చాయి")
        assert r.affected_area_acres is None

    # ─── PERCENTAGE ───────────────────────────────────────────────────────

    def test_percentage_symbol(self):
        r = self.e.extract("80% పంట నష్టపోయింది")
        assert r.loss_percentage == 80.0

    def test_percentage_telugu_word(self):
        r = self.e.extract("80 శాతం నష్టం జరిగింది")
        assert r.loss_percentage == 80.0

    # ─── LOCATION ─────────────────────────────────────────────────────────

    def test_telangana_district(self):
        r = self.e.extract("నా పొలం కరీంనగర్ జిల్లాలో ఉంది")
        assert r.district == "కరీంనగర్"
        assert r.state == "తెలంగాణ"

    def test_ap_district(self):
        r = self.e.extract("మా పొలం కృష్ణా జిల్లాలో పెనుగంచిప్రోలులో ఉంది")
        assert r.district == "కృష్ణా"
        assert r.state == "ఆంధ్రప్రదేశ్"

    def test_no_district_returns_none(self):
        r = self.e.extract("నమస్కారం")
        assert r.district is None

    # ─── TELUGU TEXT PRESERVATION ─────────────────────────────────────────

    def test_telugu_name_preserved_exactly(self):
        name = "రాఘవేంద్ర రెడ్డి"
        result = self.e.extract_name(name)
        assert result == name, "Telugu name must be preserved character-for-character"

    def test_telugu_digit_normalization(self):
        """Telugu numeral ౫ = 5"""
        r = self.e.extract("౫ ఎకరాలు నష్టపోయాయి")
        assert r.affected_area_acres == 5.0

    def test_telugu_digits_zero_through_nine(self):
        """All Telugu digits must be recognized."""
        from app.services.extractor import TELUGU_DIGIT_MAP, _normalize_telugu_digits
        telugu_zero_to_nine = "౦౧౨౩౪౫౬౭౮౯"
        normalized = _normalize_telugu_digits(telugu_zero_to_nine)
        assert normalized == "0123456789"

    # ─── NAME EXTRACTION ──────────────────────────────────────────────────

    def test_name_plain_telugu(self):
        name = self.e.extract_name("రాఘవేంద్ర రెడ్డి")
        assert name == "రాఘవేంద్ర రెడ్డి"

    def test_name_with_preamble_telugu(self):
        name = self.e.extract_name("నా పేరు రాఘవేంద్ర రెడ్డి")
        assert name is not None
        assert "రాఘవేంద్ర" in name

    def test_name_english_preamble(self):
        name = self.e.extract_name("my name is Raghavendra Reddy")
        assert name is not None

    # ─── NO DATA INVENTION ────────────────────────────────────────────────

    def test_no_data_invented_from_greeting(self):
        """Extractor must NEVER invent data."""
        r = self.e.extract("హలో")
        assert r.crop_type is None
        assert r.incident_type is None
        assert r.incident_date is None
        assert r.affected_area_acres is None
        assert r.district is None

    def test_existing_fields_not_overwritten(self):
        """Existing non-None values must NOT be overwritten."""
        existing = ExtractedFields(crop_type="పత్తి")
        # Input mentions rice — should NOT overwrite existing cotton
        r = self.e.extract("వరి పంట నష్టం", existing)
        # Actually rice IS in input, so it depends on the logic.
        # The rule: if existing.crop_type is not None, don't overwrite
        assert r.crop_type == "పత్తి", "Existing crop_type must not be overwritten"


class TestClaimReadyLogic:
    """Pure unit tests for ClaimReady engine."""

    def setup_method(self):
        from app.services.claimready import ClaimReadyService
        self.svc = ClaimReadyService()

    def _make_report(self, **kwargs):
        """Make a mock report object."""
        class MockReport:
            pass
        r = MockReport()
        # Required fields
        r.session_id = "test-session"
        r.farmer_name = None
        r.state = None
        r.district = None
        r.village = None
        r.crop_type = None
        r.incident_type = None
        r.incident_date = None
        r.affected_area_acres = None
        r.loss_percentage = None
        r.loss_description = None
        for k, v in kwargs.items():
            setattr(r, k, v)
        return r

    def test_empty_report_zero_score(self):
        r = self._make_report()
        check = self.svc.evaluate(r)
        assert float(check.score_pct) == 0.0
        assert check.is_claimready is False

    def test_all_required_fields_complete(self):
        r = self._make_report(
            farmer_name="రాఘవేంద్ర రెడ్డి",
            district="కృష్ణా",
            crop_type="వరి",
            incident_type="వరదలు",
            incident_date=date(2026, 10, 15),
            affected_area_acres=3.0,
            loss_description="వరదల వల్ల పంట నష్టం",
        )
        check = self.svc.evaluate(r)
        assert float(check.score_pct) == 100.0
        assert check.is_claimready is True
        assert len(check.missing_required) == 0

    def test_approval_flags_always_false(self):
        """BUSINESS INVARIANT: These flags must ALWAYS be False."""
        r = self._make_report(
            farmer_name="రాఘవేంద్ర",
            district="కృష్ణా",
            crop_type="వరి",
            incident_type="వరదలు",
            incident_date=date(2026, 10, 15),
        )
        check = self.svc.evaluate(r)
        response = self.svc.build_response(check, "test-session")
        assert response["is_insurance_eligible"] is False, "INVARIANT VIOLATED"
        assert response["is_claim_approved"] is False, "INVARIANT VIOLATED"
        assert response["is_damage_verified"] is False, "INVARIANT VIOLATED"

    def test_disclaimer_always_in_response(self):
        r = self._make_report()
        check = self.svc.evaluate(r)
        response = self.svc.build_response(check, "test-session")
        assert "disclaimer" in response
        assert len(response["disclaimer"]) > 20

    def test_whitespace_treated_as_missing(self):
        r = self._make_report(farmer_name="   ")
        check = self.svc.evaluate(r)
        missing = [m["field"] for m in check.missing_required]
        assert "farmer_name" in missing

    def test_missing_field_has_telugu_label(self):
        r = self._make_report()
        check = self.svc.evaluate(r)
        for missing in check.missing_required:
            assert "label_te" in missing
            assert len(missing["label_te"]) > 0

    def test_recommended_missing_does_not_block_claimready(self):
        """Missing recommended fields must NOT make is_claimready False."""
        r = self._make_report(
            farmer_name="రాఘవేంద్ర",
            district="కృష్ణా",
            crop_type="వరి",
            incident_type="వరదలు",
            incident_date=date(2026, 10, 15),
            affected_area_acres=2.0,
            loss_description="వరద నష్టం",
            # All recommended absent
        )
        check = self.svc.evaluate(r)
        assert check.is_claimready is True
        assert len(check.missing_recommended) > 0

    def test_score_is_proportional(self):
        """Score = required_present / total_required * 100."""
        from app.services.claimready import REQUIRED_FIELDS
        total = len(REQUIRED_FIELDS)
        # Provide exactly 2 of the required fields
        r = self._make_report(
            farmer_name="రాఘవేంద్ర",
            district="కృష్ణా",
        )
        check = self.svc.evaluate(r)
        expected = round((2 / total) * 100, 2)
        assert float(check.score_pct) == expected


def run_tests():
    """Run all unit tests and report results."""
    import traceback

    test_classes = [TestEntityExtractor, TestClaimReadyLogic]
    passed = 0
    failed = 0
    errors = []

    for cls in test_classes:
        instance = cls()
        methods = [m for m in dir(instance) if m.startswith("test_")]
        for method_name in methods:
            try:
                if hasattr(instance, "setup_method"):
                    instance.setup_method()
                getattr(instance, method_name)()
                passed += 1
                print(f"  ✅ {cls.__name__}.{method_name}")
            except AssertionError as e:
                failed += 1
                errors.append((cls.__name__, method_name, str(e)))
                print(f"  ❌ {cls.__name__}.{method_name}: {e}")
            except Exception as e:
                failed += 1
                errors.append((cls.__name__, method_name, f"{type(e).__name__}: {e}"))
                print(f"  💥 {cls.__name__}.{method_name}: {type(e).__name__}: {e}")
                traceback.print_exc()

    print(f"\n{'─'*60}")
    print(f"Results: {passed} passed, {failed} failed")
    return passed, failed, errors


if __name__ == "__main__":
    print("\nBhimaVaani — Unit Tests (no DB required)")
    print("=" * 60)
    passed, failed, errors = run_tests()
    sys.exit(0 if failed == 0 else 1)
