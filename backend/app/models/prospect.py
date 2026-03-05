"""
Pydantic v2 models for the prospects domain.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class ProspectingRequest(BaseModel):
    """Body for POST /api/v1/prospecting/start"""
    search_term: str    # Ej: "peluquerías"
    location: str       # Ej: "Madrid, España"
    max_results: int = 20


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class ProspectResponse(BaseModel):
    """Mirrors the prospects SQL table."""
    id: UUID
    created_at: datetime
    updated_at: datetime
    name: str
    address: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    contact_email: Optional[str] = None
    google_rating: Optional[float] = None
    google_reviews_count: Optional[int] = None
    status: str
    status_message: Optional[str] = None
    gmaps_data: Optional[dict] = None
    enriched_data: Optional[dict] = None
    generated_prompt: Optional[str] = None
    demo_url: Optional[str] = None
    photo_urls: Optional[list] = None
    visual_analysis: Optional[dict] = None
    data_quality_score: Optional[int] = None
    sources_used: Optional[list] = None

    model_config = ConfigDict(from_attributes=True)


class ProspectingResponse(BaseModel):
    """Result summary after a prospecting run."""
    message: str
    new_prospects_found: int
    skipped_duplicates: int


class EmailSentResponse(BaseModel):
    message: str
    email_id: str


class GeneratePromptResponse(BaseModel):
    """Extended response for the generate-prompt endpoint."""
    prospect: ProspectResponse
    data_quality_score: int = 0
    sources_used: list[str] = []
    warning: Optional[str] = None
