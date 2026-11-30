"""
Phase 2 Tests — Comprehensive Crop-Loss Report Data Model, Field Classification,
PMFBY Intimation Data Structure, Backward Compatibility, and Migration SQL Safety.
"""
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from app.models import CropReport, EvidenceFile
from app.schemas import CropReportOut, PMFBYIntimationOut
from app.services.claimready import ClaimReadyService, REQUIRED_FIELDS
from app.services.pmfby import PMFBYIntimationService


REPO_ROOT = Path(__file__).resolve().parents[2]
MIGRATION_UP = REPO_ROOT / "mysql" / "migrations" / "002_comprehensive_crop_report.sql"
MIGRATION_DOWN = REPO_ROOT / "mysql" / "migrations" / "002_comprehensive_crop_report_rollback.sql"


@pytest.mark.asyncio
async def test_comprehensive_report_fields_roundtrip(client):
    """All A-I comprehensive fields persist and round-trip cleanly via PATCH/GET."""
    s = (await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})).json()
    sid = s["session"]["id"]
    # CropReport is created on first user turn
    await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "నా పేరు డెమో రైతు"})

    payload = {
        "farmer_name": "డెమో రైతు",
        "mobile_number": "TEST-CONTACT-REDACTED",
        "state": "ఆంధ్రప్రదేశ్",
        "district": "కృష్ణా",
        "mandal": "డెమో మండలం",
        "village": "డెమో గ్రామం",
        "address": "TEST-ADDRESS-001",
        "farm_location_text": "పంట కాలువ పక్కన",
        "survey_number": "TEST-SURVEY-001",
        "land_area_acres": "5.50",
        "ownership_status": "owner",
        "crop_type": "వరి",
        "crop_variety": "BPT 5204",
        "crop_season": "Kharif",
        "sowing_date": "2026-07-10",
        "crop_growth_stage": "harvested",
        "incident_type": "వడగళ్ళ వర్షం (Hailstorm)",
        "incident_date": "2026-11-15",
        "incident_time": "సాయంత్రం 4:30",
        "incident_description": "వడగళ్ళ వాన వల్ల పంట దెబ్బతింది",
        "incident_cause": "వడగళ్ళ వర్షం",
        "affected_area_acres": "3.25",
        "loss_percentage": "60.00",
        "estimated_affected_quantity": "25 క్వింటాళ్ళు",
        "farmer_loss_estimate": "₹65,000",
        "loss_description": "గింజలు రాలిపోయాయి",
        "pmfby_enrolled": "yes",
        "insurance_company": "AIC of India",
        "insurance_policy_number": "TEST-POLICY-001",
        "insured_crop_season": "Kharif 2026",
        "insured_crop": "వరి",
        "sum_insured": "120000.00",
        "patwari_name": "డెమో అధికారి",
        "patwari_contact": "TEST-CONTACT-REDACTED",
        "revenue_circle": "డెమో రెవెన్యూ సర్కిల్",
        "witnesses": "డెమో సాక్షి",
        "local_authority_info": "VRO పరిశీలించారు",
        "review_status": "reviewed",
        "generation_consent": True,
    }

    r = await client.patch(f"/api/v1/sessions/{sid}/report", json=payload)
    assert r.status_code == 200
    data = r.json()
    validated = CropReportOut(**data)
    assert validated.farmer_name == "డెమో రైతు"
    assert validated.mobile_number == "TEST-CONTACT-REDACTED"
    assert validated.mandal == "డెమో మండలం"
    assert validated.survey_number == "TEST-SURVEY-001"
    assert validated.crop_season == "Kharif"
    assert validated.crop_growth_stage == "harvested"
    assert validated.incident_time == "సాయంత్రం 4:30"
    assert validated.pmfby_enrolled == "yes"
    assert validated.sum_insured == Decimal("120000.00")
    assert validated.review_status == "reviewed"
    assert validated.generation_consent is True


@pytest.mark.asyncio
async def test_backward_compatibility_defaults(client):
    """Existing session creation and partial PATCH continue to work with safe defaults."""
    s = (await client.post("/api/v1/sessions/", json={"language_code": "hi", "is_demo": True})).json()
    sid = s["session"]["id"]
    # CropReport is created on first user turn
    await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "मेरा नाम राम कुमार है"})

    rep = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    assert rep["review_status"] == "draft"
    assert rep["generation_consent"] is False
    assert rep["farmer_confirmed"] is False
    assert rep["pmfby_enrolled"] is None

    r = await client.patch(
        f"/api/v1/sessions/{sid}/report",
        json={"farmer_name": "राम कुमार", "district": "सीतापुर"},
    )
    assert r.status_code == 200
    assert r.json()["farmer_name"] == "राम कुमार"


def test_field_classification_keeps_seven_required_fields():
    """ClaimReady keeps exactly 7 required fields; Patwari/VRO & loss_% never block."""
    assert len(REQUIRED_FIELDS) == 7
    svc = ClaimReadyService()
    report = CropReport(
        id="11111111-1111-1111-1111-111111111111",
        session_id="22222222-2222-2222-2222-222222222222",
        farmer_name="TEST-FARMER-001",
        district="Guntur",
        crop_type="Paddy",
        incident_type="Flood",
        incident_date=date(2026, 11, 10),
        affected_area_acres=Decimal("2.50"),
        loss_description="Standing paddy submerged",
        pmfby_enrolled="no",
    )
    check = svc.evaluate(report)
    assert check.is_claimready is True
    assert float(check.score_pct) == 100.0

    classified = svc.classify_fields(report)
    assert len(classified["required"]) == 7
    assert all(item["present"] for item in classified["required"])
    # PMFBY conditional fields should be marked not applicable when pmfby_enrolled == "no"
    cond_map = {item["field"]: item for item in classified["conditional"]}
    assert cond_map["pmfby_enrolled"]["applicable"] is True
    assert cond_map["insurance_policy_number"]["applicable"] is False
    # Patwari is optional
    opt_fields = {item["field"] for item in classified["optional"]}
    assert "patwari_name" in opt_fields
    assert "patwari_contact" in opt_fields


def test_pmfby_72h_applicability_and_invariants():
    """72h reminder applies to localized calamities / post-harvest, never universally."""
    svc = PMFBYIntimationService()

    # 1. Localized calamity (hailstorm) -> applicable_72h
    r_hail = CropReport(
        id="aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
        session_id="bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb",
        farmer_name="TEST-FARMER-002",
        district="Warangal",
        crop_type="Cotton",
        incident_type="Hailstorm",
        incident_date=date(2026, 11, 15),
        affected_area_acres=Decimal("3.0"),
        loss_description="Pods damaged",
        pmfby_enrolled="yes",
        farmer_confirmed=False,
    )
    out_hail = PMFBYIntimationOut(**svc.build(r_hail))
    assert out_hail.intimation_window_notice["applicability"] == "applicable_72h"
    assert out_hail.intimation_window_notice["show_72h_reminder"] is True
    assert out_hail.application_reference is None  # Not confirmed yet
    assert out_hail.is_official_submission is False
    assert out_hail.is_insurance_eligible is False
    assert out_hail.official_channels["krishi_rakshak_helpline"] == "14447"

    # 2. Drought (not a localized calamity or post-harvest) -> not_universal_verify
    r_drought = CropReport(
        id="cccccccc-cccc-cccc-cccc-cccccccccccc",
        session_id="dddddddd-dddd-dddd-dddd-dddddddddddd",
        farmer_name="TEST-FARMER-003",
        district="Nalgonda",
        crop_type="Paddy",
        incident_type="Drought",
        incident_date=date(2026, 10, 20),
        affected_area_acres=Decimal("2.0"),
        loss_description="Crop dried due to dry spell",
        pmfby_enrolled="yes",
        farmer_confirmed=True,
    )
    out_drought = PMFBYIntimationOut(**svc.build(r_drought))
    assert out_drought.intimation_window_notice["applicability"] == "not_universal_verify"
    assert out_drought.intimation_window_notice["show_72h_reminder"] is False
    assert out_drought.application_reference == "BVM-CCCCCCCC"

    # 3. Uninsured -> not_applicable_uninsured
    r_uninsured = CropReport(
        id="eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee",
        session_id="ffffffff-ffff-ffff-ffff-ffffffffffff",
        pmfby_enrolled="no",
        incident_type="Hailstorm",
    )
    out_uninsured = PMFBYIntimationOut(**svc.build(r_uninsured))
    assert out_uninsured.intimation_window_notice["applicability"] == "not_applicable_uninsured"
    assert out_uninsured.intimation_window_notice["show_72h_reminder"] is False


def test_pmfby_unknown_enrollment_requires_verification():
    report = CropReport(
        id="99999999-9999-9999-9999-999999999999",
        session_id="88888888-8888-8888-8888-888888888888",
        pmfby_enrolled="unknown",
        incident_type="Drought",
    )
    out = PMFBYIntimationOut(**PMFBYIntimationService().build(report))
    assert out.intimation_window_notice["applicability"] == "unknown_verify"
    assert out.intimation_window_notice["show_72h_reminder"] is False


@pytest.mark.asyncio
async def test_pmfby_intimation_endpoint_uses_shared_report(client):
    created = await client.post("/api/v1/sessions/", json={"language_code": "hi"})
    sid = created.json()["session"]["id"]
    for answer in ["राम किसान", "गाँव रामपुर, ज़िला सीतापुर", "धान", "ओलावृष्टि", "15/11/2026", "2 एकड़", "हाँ"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": answer})

    patch = await client.patch(
        f"/api/v1/sessions/{sid}/report",
        json={
            "pmfby_enrolled": "yes",
            "insurance_company": "AIC",
            "insurance_policy_number": "PMFBY-TEST-1",
        },
    )
    assert patch.status_code == 200

    response = await client.get(f"/api/v1/sessions/{sid}/pmfby-intimation")
    assert response.status_code == 200
    data = response.json()
    assert data["is_official_submission"] is False
    assert data["is_insurance_eligible"] is False
    assert data["is_claim_approved"] is False
    assert data["insurance_details"]["pmfby_enrolled"] == "yes"
    assert data["intimation_window_notice"]["applicability"] == "applicable_72h"


def test_migration_sql_safety_and_model_parity():
    """Forward migration must be non-destructive and cover all new ORM columns."""
    assert MIGRATION_UP.exists(), f"Missing {MIGRATION_UP}"

    up_sql = MIGRATION_UP.read_text(encoding="utf-8")
    down_sql = MIGRATION_DOWN.read_text(encoding="utf-8") if MIGRATION_DOWN.exists() else None

    # Safety: never drop/truncate tables or delete rows (ignore SQL comments)
    up_no_comments = "\n".join(
        line for line in up_sql.splitlines() if not line.lstrip().startswith("--")
    ).upper()
    assert "DROP TABLE" not in up_no_comments
    assert "TRUNCATE" not in up_no_comments
    assert "DELETE FROM" not in up_no_comments
    assert "INFORMATION_SCHEMA.COLUMNS" in up_no_comments

    # The forward migration must cover every new ORM column. Check rollback parity when available.
    new_report_cols = [
        "mobile_number", "mandal", "address",
        "survey_number", "land_area_acres", "ownership_status",
        "crop_season", "crop_growth_stage",
        "incident_time", "incident_cause",
        "estimated_affected_quantity", "farmer_loss_estimate",
        "pmfby_enrolled", "insured_crop_season", "insured_crop", "sum_insured",
        "patwari_contact", "local_authority_info",
        "review_status", "corrections_log", "generation_consent",
    ]
    for col in new_report_cols:
        assert hasattr(CropReport, col), f"CropReport missing {col}"
        assert f"'{col}'" in up_sql, f"Migration UP missing {col}"
        if down_sql is not None:
            assert f"'{col}'" in down_sql, f"Migration DOWN missing {col}"

    assert hasattr(EvidenceFile, "evidence_category")
    assert "'evidence_category'" in up_sql
    if down_sql is not None:
        assert "'evidence_category'" in down_sql
