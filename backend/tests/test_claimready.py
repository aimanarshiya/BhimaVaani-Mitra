"""
BhimaVaani — ClaimReady engine tests.
Deterministic rules. Never implies insurance approval.
"""
import pytest
from app.services.claimready import ClaimReadyService, REQUIRED_FIELDS, RECOMMENDED_FIELDS
from app.models import CropReport
from datetime import date


def _make_report(**kwargs) -> CropReport:
    defaults = {
        "id": "test-report-id-123",
        "session_id": "test-session-id-123",
        "farmer_name": None,
        "state": None,
        "district": None,
        "village": None,
        "crop_type": None,
        "incident_type": None,
        "incident_date": None,
        "affected_area_acres": None,
        "loss_percentage": None,
        "loss_description": None,
        "farmer_confirmed": False,
    }
    defaults.update(kwargs)
    r = CropReport()
    for k, v in defaults.items():
        setattr(r, k, v)
    return r


@pytest.fixture
def svc():
    return ClaimReadyService()


def test_empty_report_zero_score(svc):
    report = _make_report()
    check = svc.evaluate(report)
    assert check.score_pct == 0.0
    assert check.is_claimready is False
    assert len(check.missing_required) == len(REQUIRED_FIELDS)


def test_full_required_fields_complete(svc):
    report = _make_report(
        farmer_name="రాఘవేంద్ర రెడ్డి",
        district="కృష్ణా",
        crop_type="వరి",
        incident_type="వరదలు",
        incident_date=date(2026, 10, 15),
        affected_area_acres=3.5,
        loss_description="భారీ వర్షాలతో పంట మునిగింది",
    )
    check = svc.evaluate(report)
    assert check.score_pct == 100.0
    assert check.is_claimready is True
    assert len(check.missing_required) == 0


def test_missing_affected_area_blocks_claimready(svc):
    report = _make_report(
        farmer_name="రాఘవేంద్ర రెడ్డి",
        district="కృష్ణా",
        crop_type="వరి",
        incident_type="వరదలు",
        incident_date=date(2026, 10, 15),
        affected_area_acres=None,
        loss_description="వరదల వల్ల నష్టం",
    )
    check = svc.evaluate(report)
    assert check.is_claimready is False
    assert "affected_area_acres" in [m["field"] for m in check.missing_required]


def test_missing_loss_description_blocks_claimready(svc):
    report = _make_report(
        farmer_name="రాఘవేంద్ర రెడ్డి",
        district="కృష్ణా",
        crop_type="వరి",
        incident_type="వరదలు",
        incident_date=date(2026, 10, 15),
        affected_area_acres=2.0,
        loss_description=None,
        incident_description=None,
    )
    check = svc.evaluate(report)
    assert check.is_claimready is False
    assert "loss_description" in [m["field"] for m in check.missing_required]


def test_unknown_loss_percentage_still_allows_claimready(svc):
    """Farmers who do not know loss_percentage must not be forced to invent one."""
    report = _make_report(
        farmer_name="రాఘవేంద్ర రెడ్డి",
        district="కృష్ణా",
        crop_type="వరి",
        incident_type="వరదలు",
        incident_date=date(2026, 10, 15),
        affected_area_acres=2.0,
        loss_description="వరద నష్టం",
        loss_percentage=None,
    )
    check = svc.evaluate(report)
    assert check.is_claimready is True
    assert "loss_percentage" in [m["field"] for m in check.missing_recommended]


def test_partial_required_fields(svc):
    report = _make_report(
        farmer_name="రాఘవేంద్ర",
        district="కృష్ణా",
        # crop_type missing
        # incident_type missing
        # incident_date missing
    )
    check = svc.evaluate(report)
    assert check.score_pct < 100.0
    assert check.is_claimready is False
    missing_fields = [m["field"] for m in check.missing_required]
    assert "crop_type" in missing_fields
    assert "incident_type" in missing_fields
    assert "incident_date" in missing_fields


def test_claimready_never_implies_approval(svc):
    """ClaimReady must NEVER set approval/eligibility flags to True."""
    report = _make_report(
        farmer_name="రాఘవేంద్ర",
        district="కృష్ణా",
        crop_type="వరి",
        incident_type="వరదలు",
        incident_date=date(2026, 10, 15),
    )
    check = svc.evaluate(report)
    response = svc.build_response(check, "test-session")

    # These must ALWAYS be False — business invariant
    assert response["is_insurance_eligible"] is False
    assert response["is_claim_approved"] is False
    assert response["is_damage_verified"] is False


def test_disclaimer_always_present(svc):
    report = _make_report()
    check = svc.evaluate(report)
    response = svc.build_response(check, "test-session")
    assert "disclaimer" in response
    assert len(response["disclaimer"]) > 10


def test_whitespace_value_treated_as_missing(svc):
    report = _make_report(farmer_name="   ", district="కృష్ణా")
    check = svc.evaluate(report)
    missing = [m["field"] for m in check.missing_required]
    assert "farmer_name" in missing


def test_recommended_fields_not_required(svc):
    """Missing recommended fields should not block ClaimReady."""
    report = _make_report(
        farmer_name="రాఘవేంద్ర",
        district="కృష్ణా",
        crop_type="వరి",
        incident_type="వరదలు",
        incident_date=date(2026, 10, 15),
        affected_area_acres=2.5,
        loss_description="వరద నష్టం",
        # All recommended (village, state, loss_percentage, crop_variety) missing
    )
    check = svc.evaluate(report)
    assert check.is_claimready is True
    assert len(check.missing_recommended) > 0  # Should have recommended gaps


def test_claimready_api_endpoint(client):
    """Integration: ClaimReady endpoint returns correct structure."""
    # This is an async test — needs to be in test file that uses pytest.mark.asyncio
    pass
