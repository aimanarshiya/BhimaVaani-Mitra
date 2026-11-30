"""
BhimaVaani — Turns router.
POST /sessions/{id}/turns — submit a user turn
"""
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import ConversationTurn, Session
from app.schemas import TurnCreate, TurnOut
from app.services.conversation import ConversationService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/sessions", tags=["turns"])


@router.post("/{session_id}/turns", response_model=dict, status_code=201)
async def submit_turn(
    session_id: str,
    payload: TurnCreate,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.status != "active":
        raise HTTPException(
            status_code=409,
            detail=f"Session is {session.status} and cannot accept new turns",
        )

    svc = ConversationService(db)
    response = await svc.process_turn(
        session=session,
        user_text=payload.text,
        is_voice=payload.is_voice,
        corrected_text=payload.corrected_text,
    )

    return {
        "system_reply": response["system_reply"],
        "next_stage": response["next_stage"],
        "is_complete": response["next_stage"] == "COMPLETE",
        "report_fields_updated": list(response["report_fields"].keys()),
    }
