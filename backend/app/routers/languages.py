"""
BhimaVaani — Languages router.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Language
from app.schemas import LanguageOut

router = APIRouter(prefix="/api/v1/languages", tags=["languages"])


@router.get("/", response_model=list[LanguageOut])
async def list_languages(db: AsyncSession = Depends(get_db)):
    # The farmer-facing allowlist is explicit and does not depend on the mutable DB list.
    return [
        {"code": "hi", "name_en": "Hindi", "name_native": "हिंदी", "is_active": True},
        {"code": "te", "name_en": "Telugu", "name_native": "తెలుగు", "is_active": True},
    ]
