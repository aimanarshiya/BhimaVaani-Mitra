"""
BhimaVaani — Report API tests (integration).
"""
import pytest


async def _create_session(client) -> str:
    r = await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})
    return r.json()["session"]["id"]


@pytest.mark.asyncio
async def test_no_report_before_turns(client):
    sid = await _create_session(client)
    r = await client.get(f"/api/v1/sessions/{sid}/report")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_report_created_after_turns(client):
    sid = await _create_session(client)
    # Submit enough turns to create a report
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})
    r = await client.get(f"/api/v1/sessions/{sid}/report")
    assert r.status_code == 200
    assert "id" in r.json()
    assert r.json()["session_id"] == sid


@pytest.mark.asyncio
async def test_report_patch_field(client):
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})

    r = await client.patch(f"/api/v1/sessions/{sid}/report", json={
        "farmer_name": "రాఘవేంద్ర రెడ్డి",
        "district": "కృష్ణా",
    })
    assert r.status_code == 200
    data = r.json()
    assert data["farmer_name"] == "రాఘవేంద్ర రెడ్డి"
    assert data["district"] == "కృష్ణా"


@pytest.mark.asyncio
async def test_report_rejects_invalid_area_and_loss_percentage(client):
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})
    negative_area = await client.patch(f"/api/v1/sessions/{sid}/report", json={"affected_area_acres": -1})
    excessive_loss = await client.patch(f"/api/v1/sessions/{sid}/report", json={"loss_percentage": 101})
    assert negative_area.status_code == 422
    assert excessive_loss.status_code == 422


@pytest.mark.asyncio
async def test_report_telugu_text_preserved(client):
    """Telugu text must survive the full DB round-trip unchanged."""
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})

    telugu_name = "రాఘవేంద్ర రెడ్డి"
    await client.patch(f"/api/v1/sessions/{sid}/report", json={"farmer_name": telugu_name})

    r = await client.get(f"/api/v1/sessions/{sid}/report")
    assert r.json()["farmer_name"] == telugu_name


@pytest.mark.asyncio
async def test_claimready_endpoint(client):
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})

    # Set required fields via PATCH
    await client.patch(f"/api/v1/sessions/{sid}/report", json={
        "farmer_name": "రాఘవేంద్ర",
        "district": "కృష్ణా",
        "crop_type": "వరి",
        "incident_type": "వరదలు",
        "incident_date": "2026-10-15",
    })

    r = await client.get(f"/api/v1/sessions/{sid}/claimready")
    assert r.status_code == 200
    data = r.json()

    # Required structure
    assert "score_pct" in data
    assert "is_claimready" in data
    assert "missing_required" in data
    assert "disclaimer" in data

    # Safety invariants — ALWAYS False
    assert data["is_insurance_eligible"] is False
    assert data["is_claim_approved"] is False
    assert data["is_damage_verified"] is False


@pytest.mark.asyncio
async def test_confirmation_requires_complete_checked_report_and_preview(client):
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})

    report = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    r = await client.post(f"/api/v1/sessions/{sid}/report/confirm", json={"confirmed": True, "previewed_report_updated_at": report["updated_at"]})
    assert r.status_code == 409
    assert r.json()["detail"]["missing_required"]


@pytest.mark.asyncio
async def test_pdf_requires_confirmation(client):
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})

    # Try PDF without confirmation
    r = await client.get(f"/api/v1/sessions/{sid}/pdf")
    assert r.status_code == 409  # Conflict — not confirmed


@pytest.mark.asyncio
async def test_patch_confirmed_report_rejected(client):
    """Cannot edit a report after farmer confirms it."""
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})

    await client.patch(f"/api/v1/sessions/{sid}/report", json={
        "farmer_name": "రాఘవేంద్ర", "district": "కృష్ణా", "crop_type": "వరి",
        "incident_type": "వరదలు", "incident_date": "2026-10-15",
        "affected_area_acres": 3.0, "loss_description": "వరద నష్టం",
    })
    await client.get(f"/api/v1/sessions/{sid}/claimready")
    report = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    payload = {"confirmed": True, "previewed_report_updated_at": report["updated_at"]}
    confirmed = await client.post(f"/api/v1/sessions/{sid}/report/confirm", json=payload)
    assert confirmed.status_code == 200

    r = await client.patch(f"/api/v1/sessions/{sid}/report", json={"farmer_name": "వేరే పేరు"})
    assert r.status_code == 409


@pytest.mark.asyncio
async def test_duplicate_confirmation_returns_same_report_reference(client):
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})
    await client.patch(f"/api/v1/sessions/{sid}/report", json={
        "farmer_name": "రాఘవేంద్ర", "district": "కృష్ణా", "crop_type": "వరి",
        "incident_type": "వరదలు", "incident_date": "2026-10-15",
        "affected_area_acres": 3.0, "loss_description": "వరద నష్టం",
    })
    await client.get(f"/api/v1/sessions/{sid}/claimready")
    report = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    payload = {"confirmed": True, "previewed_report_updated_at": report["updated_at"]}
    first = await client.post(f"/api/v1/sessions/{sid}/report/confirm", json=payload)
    second = await client.post(f"/api/v1/sessions/{sid}/report/confirm", json=payload)
    assert first.status_code == second.status_code == 200
    assert first.json()["report_id"] == second.json()["report_id"]
    assert first.json()["reference"] == second.json()["reference"]


@pytest.mark.asyncio
async def test_confirmation_rejects_stale_preview_after_correction(client):
    sid = await _create_session(client)
    for text in ["హలో", "రాఘవేంద్ర"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})
    await client.patch(f"/api/v1/sessions/{sid}/report", json={
        "farmer_name": "రాఘవేంద్ర", "district": "కృష్ణా", "crop_type": "వరి",
        "incident_type": "వరదలు", "incident_date": "2026-10-15",
        "affected_area_acres": 3.0, "loss_description": "వరద నష్టం",
    })
    await client.get(f"/api/v1/sessions/{sid}/claimready")
    stale_at = (await client.get(f"/api/v1/sessions/{sid}/report")).json()["updated_at"]
    await client.patch(f"/api/v1/sessions/{sid}/report", json={"village": "కొత్త గ్రామం"})
    r = await client.post(f"/api/v1/sessions/{sid}/report/confirm", json={"confirmed": True, "previewed_report_updated_at": stale_at})
    assert r.status_code == 409
