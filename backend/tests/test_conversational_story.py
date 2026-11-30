"""
BhimaVaani — Conversational Story-to-Report Regression Tests (Scenarios A–K).
"""
from datetime import date, timedelta

import pytest


def test_hindi_kal_without_past_context_is_not_assumed_to_be_yesterday():
    from app.services.extractor import EntityExtractor

    extractor = EntityExtractor()
    assert extractor._extract_date("कल नुकसान होगा") is None
    assert extractor._extract_date("कल नुकसान हुआ होगा") is None
    assert extractor._extract_date("कल बाढ़ से खराब हुई") == date.today() - timedelta(days=1)
    assert extractor._extract_date("परसों फसल खराब हुई") == date.today() - timedelta(days=2)
    assert extractor._extract_date("बाढ़ अप्रैल में आई") is None
    assert extractor._extract_date("बाढ़ अप्रैल 15 में आई") is None
    assert extractor._extract_date("अप्रैल में 2 एकड़ नुकसान हुआ 2026") is None
    assert extractor._extract_date("बाढ़ अप्रैल 15 2026 में आई") == date(2026, 4, 15)
    assert extractor._extract_date("అక్టోబర్ నెలలో వరద") is None


@pytest.mark.asyncio
async def test_district_name_containing_no_is_not_treated_as_skip(client):
    s = (await client.post("/api/v1/sessions/", json={"language_code": "hi", "is_demo": True})).json()
    sid = s["session"]["id"]

    await client.post(
        f"/api/v1/sessions/{sid}/turns",
        json={"text": "मेरी धान की फसल कल बाढ़ से खराब हो गई"},
    )
    await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "सीमा देवी"})
    result = await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "Noida"})

    assert result.json()["next_stage"] == "STAGE_7_AREA"
    report = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    assert report["district"] == "Noida"


@pytest.mark.asyncio
async def test_scenario_a_full_story_hindi_skips_unnecessary_followups(client):
    """Scenario A (HI): Farmer supplies all 7 required fields in Turn 1 story -> jumps to STAGE_8_EVIDENCE."""
    s = (await client.post("/api/v1/sessions/", json={"language_code": "hi", "is_demo": True})).json()
    sid = s["session"]["id"]

    story = (
        "मेरा नाम राम कुमार है, गाँव रामपुर जिला सीतापुर में मेरी 3 एकड़ धान की फसल "
        "कल बाढ़ और भारी बारिश से खराब हो गई।"
    )
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": story, "is_voice": True})
    assert r.status_code == 201
    data = r.json()
    # Must jump straight to STAGE_8_EVIDENCE without asking name/location/crop/incident/date/area again!
    assert data["next_stage"] == "STAGE_8_EVIDENCE"

    rep = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    assert rep["farmer_name"] == "राम कुमार"
    assert rep["district"] == "सीतापुर"
    assert rep["village"] == "रामपुर"
    assert rep["crop_type"] == "धान"
    assert rep["incident_type"] == "बाढ़"
    assert rep["incident_date"] is not None
    assert float(rep["affected_area_acres"]) == 3.0
    assert story in rep["incident_description"]

    cr = (await client.get(f"/api/v1/sessions/{sid}/claimready")).json()
    assert cr["is_claimready"] is True
    assert cr["score_pct"] == 100.0


@pytest.mark.asyncio
async def test_scenario_a_full_story_telugu_skips_unnecessary_followups(client):
    """Scenario A (TE): Farmer supplies all 7 required fields in Turn 1 story -> jumps to STAGE_8_EVIDENCE."""
    s = (await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})).json()
    sid = s["session"]["id"]

    story = (
        "నా పేరు వెంకటేశ్వర రావు, గ్రామం కొత్తపల్లి జిల్లా కృష్ణాలో నా 4 ఎకరాల వరి పంట "
        "నిన్న వరదలు వల్ల దెబ్బతిన్నది."
    )
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": story, "is_voice": True})
    assert r.status_code == 201
    assert r.json()["next_stage"] == "STAGE_8_EVIDENCE"

    rep = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    assert rep["farmer_name"] == "వెంకటేశ్వర రావు"
    assert rep["district"] == "కృష్ణా"
    assert rep["crop_type"] == "వరి (ధాన్యం)"
    assert rep["incident_date"] is not None
    assert float(rep["affected_area_acres"]) == 4.0

    cr = (await client.get(f"/api/v1/sessions/{sid}/claimready")).json()
    assert cr["is_claimready"] is True


@pytest.mark.asyncio
async def test_scenario_b_partial_story_asks_only_missing_fields(client):
    """Scenario B & H: Partial story (crop + incident + date) skips those questions and asks only missing fields."""
    s = (await client.post("/api/v1/sessions/", json={"language_code": "hi", "is_demo": True})).json()
    sid = s["session"]["id"]

    # Turn 1: crop, incident, date provided — name, district, area missing
    r1 = await client.post(
        f"/api/v1/sessions/{sid}/turns",
        json={"text": "मेरी धान की फसल कल बाढ़ से खराब हो गई", "is_voice": True},
    )
    assert r1.status_code == 201
    assert r1.json()["next_stage"] == "STAGE_2_NAME"

    # Turn 2: farmer provides name -> next missing is district
    r2 = await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "सुरेश यादव", "is_voice": True})
    assert r2.json()["next_stage"] == "STAGE_3_LOCATION"

    # Turn 3: farmer provides unfamiliar district -> must NOT get stuck, skips crop/incident/date -> asks STAGE_7_AREA!
    r3 = await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "गोरखपुर", "is_voice": True})
    assert r3.json()["next_stage"] == "STAGE_7_AREA"


@pytest.mark.asyncio
async def test_scenario_d_unknown_loss_percentage_stays_none(client):
    """Scenario D: Unknown loss percentage remains None (not 0) and does not block ClaimReady."""
    s = (await client.post("/api/v1/sessions/", json={"language_code": "hi", "is_demo": True})).json()
    sid = s["session"]["id"]

    await client.post(
        f"/api/v1/sessions/{sid}/turns",
        json={"text": "मेरा नाम मोहन है, गाँव रामपुर जिला सीतापुर, धान की फसल कल बाढ़ से खराब हुई"},
    )
    # Provide area without percentage ("पता नहीं")
    r_area = await client.post(
        f"/api/v1/sessions/{sid}/turns",
        json={"text": "2 एकड़ में नुकसान हुआ, प्रतिशत पता नहीं"},
    )
    assert r_area.json()["next_stage"] == "STAGE_8_EVIDENCE"

    rep = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    assert float(rep["affected_area_acres"]) == 2.0
    assert rep["loss_percentage"] is None

    cr = (await client.get(f"/api/v1/sessions/{sid}/claimready")).json()
    assert cr["is_claimready"] is True


@pytest.mark.asyncio
async def test_scenario_e_and_i_correction_and_session_restore(client):
    """Scenario E & I: Corrections update report cleanly and session restoration preserves all data."""
    s = (await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})).json()
    sid = s["session"]["id"]

    await client.post(
        f"/api/v1/sessions/{sid}/turns",
        json={"text": "నా పేరు రమేష్, జిల్లా కృష్ణా, వరి పంట నిన్న వరదలు వల్ల 2 ఎకరాలు నష్టం"},
    )
    # Correct crop_type via PATCH
    patched = (await client.patch(f"/api/v1/sessions/{sid}/report", json={"crop_type": "పత్తి"})).json()
    assert patched["crop_type"] == "పత్తి"
    assert patched["farmer_name"] == "రమేష్"

    # Simulate session restore
    restored_session = (await client.get(f"/api/v1/sessions/{sid}")).json()
    restored_report = (await client.get(f"/api/v1/sessions/{sid}/report")).json()
    assert restored_session["stage"] == "STAGE_8_EVIDENCE"
    assert restored_report["crop_type"] == "పత్తి"
    assert restored_report["farmer_name"] == "రమేష్"
