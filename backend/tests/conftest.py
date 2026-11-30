"""
BhimaVaani — Test configuration and fixtures.
Tests run against a real in-memory SQLite database to avoid Docker dependency.
"""
import asyncio
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy import event

from app.main import app
from app.database import Base, get_db
from app.models import Language

# Use SQLite in-memory for tests (no MySQL needed)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)
TestSessionLocal = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    async with TestSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


@pytest_asyncio.fixture(scope="function")
async def db_session():
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with TestSessionLocal() as session:
        # Seed languages
        for lang_data in [
            {"code": "te", "name_en": "Telugu", "name_native": "తెలుగు", "is_active": True},
            {"code": "en", "name_en": "English", "name_native": "English", "is_active": True},
            {"code": "hi", "name_en": "Hindi", "name_native": "हिन्दी", "is_active": False},
        ]:
            lang = Language(**lang_data)
            session.add(lang)
        await session.commit()
        yield session

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session):
    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as c:
        yield c
    app.dependency_overrides.clear()
