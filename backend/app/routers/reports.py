"""
BhimaVaani — Reports router.
GET  /sessions/{id}/report — get current report state
POST /sessions/{id}/report/confirm — farmer confirms report
GET  /sessions/{id}/claimready — get ClaimReady assessment
GET  /sessions/{id}/pdf — download PDF
PATCH /sessions/{id}/report — update report fields (corrections)
"""
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.models import ClaimReadyCheck, CropReport, EvidenceFile, Session
from app.schemas import ConfirmReportRequest, CropReportOut, CropReportUpdate
from app.services.claimready import ClaimReadyService
from app.services.pdf import PDFService
from app.services.pmfby import PMFBYIntimationService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/sessions", tags=["reports"])
settings = get_settings()


async def _get_report_or_404(session_id: str, db: AsyncSession) -> CropReport:
    result = await db.execute(
        select(CropReport).where(CropReport.session_id == session_id)
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found for this session")
    return report


@router.get("/{session_id}/report", response_model=CropReportOut)
async def get_report(session_id: str, db: AsyncSession = Depends(get_db)):
    return await _get_report_or_404(session_id, db)


@router.patch("/{session_id}/report", response_model=CropReportOut)
async def update_report(
    session_id: str,
    payload: CropReportUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Allow farmer to correct specific fields."""
    report = await _get_report_or_404(session_id, db)
    if report.farmer_confirmed:
        raise HTTPException(status_code=409, detail="Report already confirmed")

    update_data = payload.model_dump(exclude_unset=True)
    for k, v in update_data.items():
        setattr(report, k, v)
    report.updated_at = datetime.utcnow()
    db.add(report)
    await db.commit()
    await db.refresh(report)
    return report


@router.post("/{session_id}/report/confirm", response_model=dict)
async def confirm_report(
    session_id: str,
    payload: ConfirmReportRequest,
    db: AsyncSession = Depends(get_db),
):
    """Farmer explicitly confirms the report before PDF generation."""
    if not payload.confirmed:
        raise HTTPException(status_code=400, detail="Confirmation not given")

    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    report = await _get_report_or_404(session_id, db)
    # Confirmation is idempotent and requires the latest current completeness
    # check to be complete. The client must visit the report/check screens first.
    if report.farmer_confirmed:
        return {"confirmed": True, "report_id": report.id, "reference": f"BVM-{report.id[:8].upper()}"}

    previewed_at = payload.previewed_report_updated_at
    stored_updated_at = report.updated_at
    if previewed_at.tzinfo is not None:
        previewed_at = previewed_at.replace(tzinfo=None)
    if stored_updated_at.tzinfo is not None:
        stored_updated_at = stored_updated_at.replace(tzinfo=None)
    if previewed_at != stored_updated_at:
        raise HTTPException(status_code=409, detail="The report changed after preview. Review the latest report before confirming.")

    cr_result = await db.execute(
        select(ClaimReadyCheck)
        .where(ClaimReadyCheck.session_id == session_id)
        .order_by(ClaimReadyCheck.checked_at.desc())
        .limit(1)
    )
    check = cr_result.scalar_one_or_none()
    svc = ClaimReadyService()
    current = svc.evaluate(report)
    if not check or check.checked_at < report.updated_at or not check.is_claimready or not current.is_claimready:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Review the current report and complete all required fields before confirmation.",
                "missing_required": current.missing_required,
            },
        )

    report.farmer_confirmed = True
    report.confirmed_at = datetime.utcnow()
    session.status = "completed"
    session.completed_at = datetime.utcnow()
    db.add(report)
    db.add(session)
    await db.commit()

    return {"confirmed": True, "report_id": report.id, "reference": f"BVM-{report.id[:8].upper()}"}


@router.get("/{session_id}/claimready", response_model=dict)
async def get_claimready(session_id: str, db: AsyncSession = Depends(get_db)):
    """
    Evaluate and return ClaimReady status.
    IMPORTANT: This endpoint NEVER implies insurance eligibility or approval.
    """
    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    report = await _get_report_or_404(session_id, db)
    svc = ClaimReadyService()
    check = svc.evaluate(report)

    # Persist the check
    db.add(check)
    await db.commit()

    return svc.build_response(check, session_id, session.language_code)


@router.get("/{session_id}/pmfby-intimation", response_model=dict)
async def get_pmfby_intimation(session_id: str, db: AsyncSession = Depends(get_db)):
    """Prepare an application-generated PMFBY-oriented intimation summary."""
    session = (await db.execute(select(Session).where(Session.id == session_id))).scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    report = await _get_report_or_404(session_id, db)
    evidence_result = await db.execute(
        select(EvidenceFile).where(EvidenceFile.report_id == report.id)
    )
    evidence_files = evidence_result.scalars().all()
    return PMFBYIntimationService().build(report, list(evidence_files))


@router.get("/{session_id}/pdf")
async def download_pdf(session_id: str, db: AsyncSession = Depends(get_db)):
    """Generate and download bilingual PDF."""
    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    report = await _get_report_or_404(session_id, db)
    if not report.farmer_confirmed:
        raise HTTPException(
            status_code=409,
            detail="Report must be confirmed by farmer before PDF generation"
        )

    # Get evidence files
    ev_result = await db.execute(
        select(EvidenceFile).where(EvidenceFile.report_id == report.id)
    )
    evidence_files = ev_result.scalars().all()

    # Get latest ClaimReady check
    cr_result = await db.execute(
        select(ClaimReadyCheck)
        .where(ClaimReadyCheck.session_id == session_id)
        .order_by(ClaimReadyCheck.checked_at.desc())
        .limit(1)
    )
    cr_check = cr_result.scalar_one_or_none()
    cr_data = None
    if cr_check:
        svc = ClaimReadyService()
        cr_data = svc.build_response(cr_check, session_id)

    # Generate PDF
    pdf_svc = PDFService(pdf_dir=settings.pdf_dir)
    pdf_path = pdf_svc.generate(
        report=report,
        evidence_files=list(evidence_files),
        is_demo=session.is_demo,
        claimready_data=cr_data,
        language_code=session.language_code,
    )

    if pdf_path is None:
        raise HTTPException(
            status_code=503,
            detail=(
                "PDF generation is not available in this environment. "
                "WeasyPrint requires the Docker container. "
                "Start the application with docker-compose up."
            ),
        )

    # Save path to report
    report.pdf_path = pdf_path
    db.add(report)
    await db.commit()

    return FileResponse(
        path=pdf_path,
        media_type="application/pdf",
        filename=f"BhimaVaani_CropLossReport_{report.id[:8]}.pdf",
    )
