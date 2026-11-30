"""
BhimaVaani — Session creation and retrieval tests.
"""
import pytest


@pytest.mark.asyncio
async def test_create_session_telugu(client):
    r = await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})
    assert r.status_code == 201
    data = r.json()
    assert "session" in data
    assert "greeting" in data
    assert data["session"]["language_code"] == "te"
    assert data["session"]["stage"] == "STAGE_2_NAME"
    assert data["session"]["status"] == "active"
    assert data["session"]["is_demo"] is True
    # Greeting must be in Telugu (non-empty)
    assert len(data["greeting"]) > 0


@pytest.mark.asyncio
async def test_create_session_hindi_even_when_db_row_is_inactive(client):
    """Explicit Hindi selection must remain Hindi, regardless of DB active flag."""
    r = await client.post("/api/v1/sessions/", json={"language_code": "hi", "is_demo": True})
    assert r.status_code == 201
    data = r.json()
    assert data["session"]["language_code"] == "hi"
    assert "नमस्ते" in data["greeting"]


@pytest.mark.asyncio
async def test_unsupported_language_does_not_fall_back(client):
    r = await client.post("/api/v1/sessions/", json={"language_code": "en"})
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_get_session(client):
    # Create
    create_r = await client.post("/api/v1/sessions/", json={"language_code": "te"})
    session_id = create_r.json()["session"]["id"]
    # Retrieve
    r = await client.get(f"/api/v1/sessions/{session_id}")
    assert r.status_code == 200
    assert r.json()["id"] == session_id


@pytest.mark.asyncio
async def test_get_nonexistent_session(client):
    r = await client.get("/api/v1/sessions/nonexistent-uuid-1234")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_turns_for_nonexistent_session_is_404(client):
    r = await client.get("/api/v1/sessions/no-such-session/turns")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_turns_after_create(client):
    """Creating a session should produce at least 1 system greeting turn."""
    create_r = await client.post("/api/v1/sessions/", json={"language_code": "te"})
    session_id = create_r.json()["session"]["id"]
    r = await client.get(f"/api/v1/sessions/{session_id}/turns")
    assert r.status_code == 200
    turns = r.json()
    assert len(turns) >= 1
    assert turns[0]["role"] == "system"
    # Greeting contains Telugu
    assert len(turns[0]["raw_text"]) > 10


@pytest.mark.asyncio
async def test_languages_endpoint(client):
    r = await client.get("/api/v1/languages/")
    assert r.status_code == 200
    langs = r.json()
    assert [(l["code"], l["name_native"]) for l in langs] == [("hi", "हिंदी"), ("te", "తెలుగు")]
