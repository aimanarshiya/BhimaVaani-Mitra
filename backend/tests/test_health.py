"""
BhimaVaani — Health endpoint tests.
"""
import pytest


@pytest.mark.asyncio
async def test_health_ok(client):
    r = await client.get("/api/v1/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] in ("ok", "degraded")
    assert "version" in data
    assert "demo_mode" in data
    assert "tts_provider" in data
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_health_has_db_field(client):
    r = await client.get("/api/v1/health")
    assert r.status_code == 200
    assert "db_connected" in r.json()


@pytest.mark.asyncio
async def test_root_endpoint(client):
    r = await client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert data["app"] == "BhimaVaani"
    assert "docs" in data
