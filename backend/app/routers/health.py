"""
BhimaVaani — Health check router.
"""
from datetime import datetime

import logging

from fastapi import APIRouter, Depends, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.schemas import HealthOut

router = APIRouter(prefix="/api/v1", tags=["health"])
settings = get_settings()
logger = logging.getLogger(__name__)


@router.get("/health", response_model=HealthOut)
async def health_check(response: Response, db: AsyncSession = Depends(get_db)):
    db_ok = False
    try:
        await db.execute(text("SELECT 1"))
        db_ok = True
    except Exception as exc:
        logger.warning("Health check database query failed: %s", type(exc).__name__)
        response.status_code = 503

    return HealthOut(
        status="ok" if db_ok else "degraded",
        db_connected=db_ok,
        demo_mode=settings.demo_mode,
        tts_provider=settings.tts_provider,
        timestamp=datetime.utcnow(),
    )
