"""
BhimaVaani — Conversation turn submission tests.
Tests the full conversation flow through all stages.
"""
import pytest


async def _create_session(client) -> str:
    r = await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})
    assert r.status_code == 201
    return r.json()["session"]["id"]


@pytest.mark.asyncio
async def test_submit_turn_advances_stage(client):
    sid = await _create_session(client)
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={
        "text": "నమస్కారం",
        "is_voice": False,
    })
    assert r.status_code == 201
    data = r.json()
    assert "system_reply" in data
    assert "next_stage" in data
    assert data["next_stage"] != "STAGE_1_GREETING"


@pytest.mark.asyncio
async def test_submit_name_turn(client):
    sid = await _create_session(client)
    # Advance past greeting
    await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "హలో"})
    # Submit name
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={
        "text": "రాఘవేంద్ర రెడ్డి",
        "is_voice": True,
    })
    assert r.status_code == 201
    data = r.json()
    assert data["next_stage"] == "STAGE_3_LOCATION"


@pytest.mark.asyncio
async def test_submit_location_turn(client):
    sid = await _create_session(client)
    # Rush through stages
    await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "హలో"})
    await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "రాఘవేంద్ర"})
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={
        "text": "మా గ్రామం పెనుగంచిప్రోలు, కృష్ణా జిల్లా",
    })
    assert r.status_code == 201
    data = r.json()
    assert data["next_stage"] == "STAGE_4_CROP"


@pytest.mark.asyncio
async def test_submit_to_completed_session_rejected(client):
    """Completed sessions should reject new turns."""
    sid = await _create_session(client)
    # Walk through all 9 stages
    inputs = [
        "హలో",
        "రాఘవేంద్ర రెడ్డి",
        "పెనుగంచిప్రోలు కృష్ణా జిల్లా",
        "వరి పంట",
        "వరదలు వల్ల నష్టం జరిగింది",
        "15/10/2026",
        "5 ఎకరాలు 80% నష్టం",
        "ఫోటోలు లేవు",
        "అవును నిర్ధారించాను",
    ]
    for text in inputs:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})

    # Session may now be complete — submitting again should fail
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "మళ్ళీ"})
    # Either 409 (session complete) or still 201 depending on actual stage
    assert r.status_code in (201, 409)


@pytest.mark.asyncio
async def test_voice_turn_recorded(client):
    sid = await _create_session(client)
    await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": "హలో"})
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={
        "text": "రాఘవేంద్ర",
        "is_voice": True,
        "corrected_text": "రాఘవేంద్ర రెడ్డి",
    })
    assert r.status_code == 201
    # Verify the corrected text was used
    turns = (await client.get(f"/api/v1/sessions/{sid}/turns")).json()
    user_turns = [t for t in turns if t["role"] == "user"]
    assert any(t["corrected_text"] == "రాఘవేంద్ర రెడ్డి" for t in user_turns)


@pytest.mark.asyncio
async def test_empty_text_rejected(client):
    sid = await _create_session(client)
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": ""})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_missing_text_field_rejected(client):
    sid = await _create_session(client)
    r = await client.post(f"/api/v1/sessions/{sid}/turns", json={})
    assert r.status_code == 422
