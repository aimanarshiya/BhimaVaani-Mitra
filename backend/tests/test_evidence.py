"""
BhimaVaani — Evidence upload & security validation tests.
"""
import io
import pytest
from starlette.datastructures import UploadFile

from app.routers import evidence as evidence_router


async def _create_session_with_report(client) -> tuple[str, str]:
    r = await client.post("/api/v1/sessions/", json={"language_code": "te", "is_demo": True})
    sid = r.json()["session"]["id"]
    for text in ["హలో", "రాఘవేంద్ర", "కృష్ణా జిల్లా"]:
        await client.post(f"/api/v1/sessions/{sid}/turns", json={"text": text})
    report_r = await client.get(f"/api/v1/sessions/{sid}/report")
    report_id = report_r.json()["id"] if report_r.status_code == 200 else None
    return sid, report_id


VALID_JPEG = bytes([
    0xFF, 0xD8, 0xFF, 0xE0, 0x00, 0x10, 0x4A, 0x46, 0x49, 0x46, 0x00, 0x01,
    0x01, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00, 0x00, 0xFF, 0xD9,
])
VALID_PNG = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00"
VALID_PDF = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF\n"


@pytest.mark.asyncio
async def test_upload_valid_image(client):
    sid, _ = await _create_session_with_report(client)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("test_crop.jpg", io.BytesIO(VALID_JPEG), "image/jpeg")},
        data={"description": "పంట నష్ట ఫోటో"},
    )
    assert r.status_code == 201
    data = r.json()
    assert data["original_name"] == "test_crop.jpg"
    assert data["mime_type"] == "image/jpeg"
    assert data["size_bytes"] == len(VALID_JPEG)
    assert "stored_path" not in data  # Private filesystem path must not be exposed


@pytest.mark.asyncio
async def test_upload_valid_png_and_pdf(client):
    sid, _ = await _create_session_with_report(client)
    r_png = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("field.png", io.BytesIO(VALID_PNG), "image/png")},
    )
    assert r_png.status_code == 201

    r_pdf = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("notice.pdf", io.BytesIO(VALID_PDF), "application/pdf")},
    )
    assert r_pdf.status_code == 201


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
async def test_upload_spoofed_extension_content_rejected(client):
    """Executable or HTML content renamed to .jpg must be rejected by signature check."""
    sid, _ = await _create_session_with_report(client)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("evil.jpg", io.BytesIO(b"<html><script>alert(1)</script></html>"), "image/jpeg")},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_upload_spoofed_mime_with_disallowed_ext_rejected(client):
    sid, _ = await _create_session_with_report(client)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("page.html", io.BytesIO(VALID_JPEG), "image/jpeg")},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_upload_empty_file_rejected(client):
    sid, _ = await _create_session_with_report(client)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("empty.jpg", io.BytesIO(b""), "image/jpeg")},
    )
    assert r.status_code == 422


@pytest.mark.asyncio
async def test_upload_path_traversal_filename_sanitized(client):
    sid, _ = await _create_session_with_report(client)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("../../etc/crop_photo.jpg", io.BytesIO(VALID_JPEG), "image/jpeg")},
    )
    assert r.status_code == 201
    assert r.json()["original_name"] == "crop_photo.jpg"


@pytest.mark.asyncio
async def test_upload_oversized_file_rejected_with_bounded_read(client, monkeypatch):
    sid, _ = await _create_session_with_report(client)
    big_data = b"0" * (11 * 1024 * 1024)
    original_read = UploadFile.read
    read_sizes = []

    async def tracked_read(upload, size=-1):
        read_sizes.append(size)
        return await original_read(upload, size)

    monkeypatch.setattr(UploadFile, "read", tracked_read)
    r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("big.jpg", io.BytesIO(big_data), "image/jpeg")},
        data={"description": ""},
    )
    assert r.status_code == 413
    assert read_sizes == [evidence_router.settings.max_upload_bytes + 1]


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
    upload_r = await client.post(
        f"/api/v1/sessions/{sid}/evidence",
        files={"file": ("test.jpg", io.BytesIO(VALID_JPEG), "image/jpeg")},
        data={"description": ""},
    )
    assert upload_r.status_code == 404
