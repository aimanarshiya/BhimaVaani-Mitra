"""
BhimaVaani — Evidence file upload router.
POST /sessions/{id}/evidence — upload evidence files
GET  /sessions/{id}/evidence — list uploaded files
"""
import logging
import mimetypes
import os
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
    "image/jpeg", "image/png", "image/webp", "image/gif",
    "application/pdf",
    "image/heic", "image/heif",
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".pdf", ".heic", ".heif"}


@router.post("/{session_id}/evidence", response_model=EvidenceFileOut, status_code=201)
async def upload_evidence(
    session_id: str,
    file: UploadFile = File(...),
    description: str = Form(default=""),
    db: AsyncSession = Depends(get_db),
):
    # Get report
    result = await db.execute(
        select(CropReport).where(CropReport.session_id == session_id)
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="No report found for this session")
    if report.farmer_confirmed:
        raise HTTPException(status_code=409, detail="Evidence cannot be changed after report confirmation")

    # Validate file type
    ext = Path(file.filename or "").suffix.lower()
    mime = file.content_type or mimetypes.guess_type(file.filename or "")[0] or ""

    if ext not in ALLOWED_EXTENSIONS and mime not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=422,
            detail=(
                f"File type not allowed. "
                f"Accepted: JPG, PNG, WebP, GIF, PDF. "
                f"Got: {ext or mime}"
            ),
        )

    # Read and validate size
    contents = await file.read()
    if len(contents) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum: {settings.max_upload_mb}MB",
        )

    # Store safely — no original filename in path, UUID-based
    upload_dir = Path(settings.upload_dir) / session_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid.uuid4()}{ext}"
    stored_path = upload_dir / stored_name

    with open(stored_path, "wb") as f:
        f.write(contents)

    # Save to DB
    ev = EvidenceFile(
        report_id=report.id,
        original_name=file.filename or stored_name,
        stored_path=str(stored_path),
        mime_type=mime or f"image/{ext.lstrip('.')}",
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

    logger.info(f"Evidence uploaded: session={session_id}, file={stored_name}, size={len(contents)}")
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
