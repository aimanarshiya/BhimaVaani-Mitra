"""
BhimaVaani — Evidence upload tests.
"""
import pytest
import io


async def _create_session_with_report(client) -> tuple[str, str]:
    r = await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})
    sid = r.json()["session"]["id"]
    for text in ["హలో", "రాఘవేంద్ర", "కృష్ణా జిల్లా"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})
    report_r = await client.get(f"/api/v1/sessions/{sid}/report")
    report_id = report_r.json()["id"] if report_r.status_code == 200 else None
    return sid, report_id


@pytest.mark.asyncio
async def test_upload_valid_image(client, tmp_path):
    sid, _ = await _create_session_with_report(client)
    # Create a minimal valid JPEG (1x1 white pixel)
    jpeg_bytes = bytes([
        0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01,
        0x01, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0xFF, 0xDB, 0x00, 0x43,
        0x00, 0x08, 0x06, 0x06, 0x07, 0x06, 0x05, 0x08, 0x07, 0x07, 0x07, 0x09,
        0x09, 0x08, 0x0A, 0x0C, 0x14, 0x0D, 0x0C, 0x0B, 0x0B, 0x0C, 0x19, 0x12,
        0x13, 0x0F, 0x14, 0x1D, 0x1A, 0x1F, 0x1E, 0x1D, 0x1A, 0x1C, 0x1C, 0x20,
        0x24, 0x2E, 0x27, 0x20, 0x22, 0x2C, 0x23, 0x1C, 0x1C, 0x28, 0x37, 0x29,
        0x2C, 0x30, 0x31, 0x34, 0x34, 0x34, 0x1F, 0x27, 0x39, 0x3D, 0x38, 0x32,
        0x3C, 0x2E, 0x33, 0x34, 0x32, 0xFF, 0xC0, 0x00, 0x0B, 0x08, 0x00, 0x01,
        0x00, 0x01, 0x01, 0x01, 0x11, 0x00, 0xFF, 0xC4, 0x00, 0x14, 0x00, 0x01,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0xFF, 0xC4, 0x00, 0x14, 0x10, 0x01, 0x00, 0x00,
        0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
        0x00, 0x00, 0xFF, 0xDA, 0x00, 0x08, 0x01, 0x01, 0x00, 0x00, 0x3F, 0x00,
        0x7F, 0xFF, 0xD9,
    ])

    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("test_crop.jpg", io.BytesIO(jpeg_bytes), "image/jpeg")},
        data={"description": "పంట నష్ట ఫోటో"},
    )
    assert r.status_code == 201
    data = r.json()
    assert data["original_name"] == "test_crop.jpg"
    assert data["mime_type"] == "image/jpeg"
    assert data["size_bytes"] == len(jpeg_bytes)


@pytest.mark.asyncio
async def test_upload_invalid_file_type_rejected(client):
    sid, _ = await _create_session_with_report(client)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("malware.exe", io.BytesIO(b"MZ\x90\x00"), "application/octet-stream")},
        data={"description": ""},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_upload_oversized_file_rejected(client):
    sid, _ = await _create_session_with_report(client)
    # 11MB file (over 10MB limit)
    big_data = b"0" * (11 * 1024 * 1024)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("big.jpg", io.BytesIO(big_data), "image/jpeg")},
        data={"description": ""},
    )
    assert r.status_code == 413


@pytest.mark.asyncio
async def test_list_evidence(client):
    sid, _ = await _create_session_with_report(client)
    r = await client.get(f"/api/v1/sessions/{sid}/evidence")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


@pytest.mark.asyncio
async def test_no_report_upload_rejected(client):
    """Cannot upload evidence if no report exists for session."""
    r = await client.post("/api/v1/sessions/", json={"language_code": "te"})
    sid = r.json()["session"]["id"]
    # No turns submitted — no report created
    upload_r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("test.jpg", io.BytesIO(b"fake"), "image/jpeg")},
        data={"description": ""},
    )
    assert upload_r.status_code == 404
