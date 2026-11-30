"""
BhimaVaani — Health endpoint tests.
"""
import logging

import pytest
from fastapi import Response
from starlette.requests import Request

from app.main import global_exception_handler
from app.routers.health import health_check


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


@pytest.mark.asyncio
async def test_openapi_spec_is_available_under_api_prefix(client):
    response = await client.get("/api/openapi.json")
    assert response.status_code == 200
    assert "/api/v1/health" in response.json()["paths"]


@pytest.mark.asyncio
async def test_health_returns_503_when_database_is_unavailable(caplog):
    class UnavailableDatabase:
        async def execute(self, statement):
            raise RuntimeError("private database detail")

    response = Response()
    with caplog.at_level(logging.WARNING):
        result = await health_check(db=UnavailableDatabase(), response=response)

    assert response.status_code == 503
    assert result.status == "degraded"
    assert result.db_connected is False
    assert "private database detail" not in caplog.text


@pytest.mark.asyncio
async def test_unhandled_exception_does_not_log_exception_message(caplog):
    request = Request({
        "type": "http",
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/api/v1/sessions",
        "raw_path": b"/api/v1/sessions",
        "query_string": b"",
        "headers": [],
        "client": ("127.0.0.1", 12345),
        "server": ("testserver", 80),
    })

    with caplog.at_level(logging.ERROR):
        response = await global_exception_handler(
            request,
            RuntimeError("private farmer information"),
        )

    assert response.status_code == 500
    assert b"private farmer information" not in response.body
    assert "private farmer information" not in caplog.text
    assert "RuntimeError" in caplog.text
