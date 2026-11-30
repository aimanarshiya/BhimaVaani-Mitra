"""
BhimaVaani — Evidence file upload router.
POST /sessions/{id}/evidence — upload evidence files with magic-byte content validation.
GET  /sessions/{id}/evidence — list uploaded files
"""
import logging
import mimetypes
import re
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models import CropReport, EvidenceFile
from app.schemas import EvidenceFileOut

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/sessions", tags=["evidence"])
settings = get_settings()

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/gif",
    "application/pdf",
    "image/heic",
    "image/heif",
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".pdf", ".heic", ".heif"}

EXT_TO_CANONICAL_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".pdf": "application/pdf",
    ".heic": "image/heic",
    ".heif": "image/heif",
}

HEIF_BRANDS = {b"heic", b"heix", b"hevc", b"hevx", b"mif1", b"msf1"}
SAFE_SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


def _matches_signature(ext: str, contents: bytes) -> bool:
    """Verify actual file magic bytes match the declared extension."""
    if not contents:
        return False
    if ext in {".jpg", ".jpeg"}:
        return contents.startswith(b"\xFF\xD8\xFF")
    if ext == ".png":
        return contents.startswith(b"\x89PNG\r\n\x1a\n")
    if ext == ".gif":
        return contents.startswith(b"GIF87a") or contents.startswith(b"GIF89a")
    if ext == ".webp":
        return len(contents) >= 12 and contents[:4] == b"RIFF" and contents[8:12] == b"WEBP"
    if ext == ".pdf":
        return contents.startswith(b"%PDF-")
    if ext in {".heic", ".heif"}:
        return len(contents) >= 12 and contents[4:8] == b"ftyp" and contents[8:12] in HEIF_BRANDS
    return False


@router.post("/{session_id}/evidence", response_model=EvidenceFileOut, status_code=201)
async def upload_evidence(
    session_id: str,
    file: UploadFile = File(...),
    description: str = Form(default=""),
    db: AsyncSession = Depends(get_db),
):
    if not SAFE_SESSION_RE.match(session_id):
        raise HTTPException(status_code=400, detail="Invalid session identifier")

    # Get report
    result = await db.execute(
        select(CropReport).where(CropReport.session_id == session_id)
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="No report found for this session")
    if report.farmer_confirmed:
        raise HTTPException(status_code=409, detail="Evidence cannot be changed after report confirmation")

    # Sanitize filename and validate extension + declared MIME
    safe_original_name = Path(file.filename or "evidence").name[:255]
    ext = Path(safe_original_name).suffix.lower()
    raw_mime = (file.content_type or "").split(";")[0].strip().lower()
    guessed_mime = mimetypes.guess_type(safe_original_name)[0] or ""
    mime = raw_mime or guessed_mime

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=422,
            detail=(
                "File type not allowed. "
                "Accepted: JPG, PNG, WebP, GIF, HEIC, HEIF, PDF. "
                f"Got: {ext or mime}"
            ),
        )

    if raw_mime and raw_mime not in ALLOWED_TYPES and raw_mime != "application/octet-stream":
        raise HTTPException(
            status_code=422,
            detail=f"MIME type {raw_mime} is not allowed for evidence uploads.",
        )

    # Read and validate size
    contents = await file.read(settings.max_upload_bytes + 1)
    if len(contents) == 0:
        raise HTTPException(status_code=422, detail="Uploaded file is empty.")
    if len(contents) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum: {settings.max_upload_mb}MB",
        )

    # Validate actual file content signature against extension
    if not _matches_signature(ext, contents):
        raise HTTPException(
            status_code=422,
            detail=f"File content does not match declared {ext} format.",
        )

    # Store safely — UUID-based filename inside resolved upload_dir
    base_upload_dir = Path(settings.upload_dir).resolve()
    upload_dir = (base_upload_dir / session_id).resolve()
    if not upload_dir.is_relative_to(base_upload_dir):
        raise HTTPException(status_code=400, detail="Invalid upload path")
    upload_dir.mkdir(parents=True, exist_ok=True)

    stored_name = f"{uuid.uuid4()}{ext}"
    stored_path = (upload_dir / stored_name).resolve()
    if not stored_path.is_relative_to(upload_dir):
        raise HTTPException(status_code=400, detail="Invalid file path")

    with open(stored_path, "wb") as f:
        f.write(contents)

    canonical_mime = EXT_TO_CANONICAL_MIME.get(ext, mime or "application/octet-stream")

    # Save to DB
    ev = EvidenceFile(
        report_id=report.id,
        original_name=safe_original_name,
        stored_path=str(stored_path),
        mime_type=canonical_mime,
        size_bytes=len(contents),
        description=description[:500] if description else None,
    )
    db.add(ev)
    try:
        await db.commit()
        await db.refresh(ev)
    except Exception:
        await db.rollback()
        stored_path.unlink(missing_ok=True)
        raise

    logger.info("Evidence uploaded: session=%s, file=%s, size=%d", session_id, stored_name, len(contents))
    return ev


@router.get("/{session_id}/evidence", response_model=list[EvidenceFileOut])
async def list_evidence(session_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CropReport).where(CropReport.session_id == session_id)
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="No report found for this session")

    ev_result = await db.execute(
        select(EvidenceFile).where(EvidenceFile.report_id == report.id)
    )
    return ev_result.scalars().all()
