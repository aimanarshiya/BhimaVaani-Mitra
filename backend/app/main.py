"""
BhimaVaani — FastAPI application entrypoint.
Starts with DEMO_MODE=true (no paid API keys needed).
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import engine
from app.models import Base
from app.routers import evidence, health, languages, reports, sessions, tts, turns

settings = get_settings()

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("bhimavaani")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"BhimaVaani starting — env={settings.app_env}, demo={settings.demo_mode}")
    # Note: Tables are created by mysql/init/01_schema.sql on first container start.
    # We do NOT drop and recreate tables here.
    yield
    logger.info("BhimaVaani shutting down.")


app = FastAPI(
    title="BhimaVaani API",
    description=(
        "Voice-first crop loss report assistant for Indian farmers. "
        "Telugu-first. India-wide by design."
    ),
    version="2.0.0",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS — allow frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler — never leak stack traces to client
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    route = request.scope.get("route")
    route_path = getattr(route, "path", "<unmatched>")
    logger.error(
        "Unhandled exception type=%s method=%s route=%s",
        type(exc).__name__,
        request.method,
        route_path,
    )
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal error occurred. Please try again.",
            "error": type(exc).__name__,
        },
    )


# Register routers
app.include_router(health.router)
app.include_router(languages.router)
app.include_router(sessions.router)
app.include_router(turns.router)
app.include_router(reports.router)
app.include_router(evidence.router)
app.include_router(tts.router)


@app.get("/")
async def root():
    return {
        "app": "BhimaVaani",
        "version": "2.0.0",
        "tagline": "One voice interface. Every Indian farmer.",
        "docs": "/api/docs",
        "health": "/api/v1/health",
        "demo_mode": settings.demo_mode,
    }
