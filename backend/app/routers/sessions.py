"""
BhimaVaani — Sessions router.
POST /sessions/ — create session
GET  /sessions/{id} — get session state
GET  /sessions/{id}/turns — get conversation history
"""
import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import ConversationTurn, Language, Session
from app.schemas import SessionCreate, SessionOut, TurnOut
from app.services.conversation import ConversationService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/sessions", tags=["sessions"])


@router.post("/", response_model=dict, status_code=201)
async def create_session(payload: SessionCreate, db: AsyncSession = Depends(get_db)):
    # Strict allowlist: never silently start a session in another language.
    lang_result = await db.execute(
        select(Language).where(Language.code == payload.language_code)
    )
    if not lang_result.scalar_one_or_none():
        raise HTTPException(status_code=422, detail="Unsupported language. Choose Hindi or Telugu.")

    session = Session(
        id=str(uuid.uuid4()),
        language_code=payload.language_code,
        is_demo=payload.is_demo,
        # The greeting itself asks for the name; the first reply must be read as that answer.
        stage="STAGE_2_NAME",
        status="active",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(session)
    await db.flush()

    # Start conversation — save greeting turn
    svc = ConversationService(db)
    greeting = await svc.start_session(session)

    await db.commit()
    await db.refresh(session)

    return {
        "session": SessionOut.model_validate(session).model_dump(),
        "greeting": greeting,
    }


@router.get("/{session_id}", response_model=SessionOut)
async def get_session(session_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Session).where(Session.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@router.get("/{session_id}/turns", response_model=list[TurnOut])
async def get_turns(session_id: str, db: AsyncSession = Depends(get_db)):
    session_result = await db.execute(select(Session).where(Session.id == session_id))
    if not session_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Session not found")
    result = await db.execute(
        select(ConversationTurn)
        .where(ConversationTurn.session_id == session_id)
        .order_by(ConversationTurn.turn_number)
    )
    return result.scalars().all()
