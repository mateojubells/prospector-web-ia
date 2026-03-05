"""
Prospector Web IA — FastAPI application entrypoint.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.prospects import router as prospects_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Validate critical configuration on startup."""
    required_vars = [
        ("SUPABASE_URL", settings.supabase_url),
        ("SUPABASE_ANON_KEY", settings.supabase_anon_key),
        ("SUPABASE_SERVICE_KEY", settings.supabase_service_key),
        ("GOOGLE_MAPS_API_KEY", settings.google_maps_api_key),
        ("GITHUB_TOKEN", settings.github_token),
        ("RESEND_API_KEY", settings.resend_api_key),
        ("FROM_EMAIL", settings.from_email),
    ]
    missing = [name for name, value in required_vars if not value]
    if missing:
        raise RuntimeError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Check your .env file."
        )
    logger.info("All environment variables validated ✓")
    logger.info("CORS origins: %s", settings.cors_origins_list)
    yield


app = FastAPI(
    title="Prospector Web IA",
    version="1.0.0",
    description="Automated outbound sales pipeline for selling websites to local businesses.",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(prospects_router)


@app.get("/health", tags=["system"])
async def health_check():
    return {"status": "ok"}
