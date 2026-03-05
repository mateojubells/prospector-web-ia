"""
API routes for the prospects domain.
All endpoints require a valid Supabase JWT (via get_current_user dependency).
"""

from __future__ import annotations

import logging
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status

from app.config import settings
from app.dependencies import get_current_user, get_supabase_admin_client, get_user_supabase_client
from app.models.prospect import (
    EmailSentResponse,
    GeneratePromptResponse,
    ProspectingRequest,
    ProspectingResponse,
    ProspectResponse,
)
from app.core.prospecting_service import run_prospecting
from app.core.enrichment_service import enrich_and_generate_prompt
from app.core.outreach_service import generate_and_send_email

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["prospects"])


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------

def _get_prospect_or_404(prospect_id: UUID, user: dict) -> dict:
    """Fetch a prospect, verifying ownership. Raises 404 if missing."""
    client = get_user_supabase_client(user["token"])
    result = (
        client.table("prospects")
        .select("*")
        .eq("id", str(prospect_id))
        .eq("user_id", user["id"])
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Prospect not found")
    return result.data[0]


def _update_prospect(prospect_id: UUID, user: dict, data: dict) -> dict:
    """Update a prospect and return the refreshed record."""
    client = get_user_supabase_client(user["token"])
    result = (
        client.table("prospects")
        .update(data)
        .eq("id", str(prospect_id))
        .eq("user_id", user["id"])
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update prospect")
    return result.data[0]


# --------------------------------------------------------------------------
# POST /api/v1/prospecting/start
# --------------------------------------------------------------------------

@router.post("/prospecting/start", response_model=ProspectingResponse)
async def start_prospecting(
    body: ProspectingRequest,
    user: dict = Depends(get_current_user),
):
    """Run the Google Maps prospecting pipeline and store qualified leads."""
    client = get_user_supabase_client(user["token"])
    try:
        result = await run_prospecting(
            search_term=body.search_term,
            location=body.location,
            max_results=body.max_results,
            user_id=user["id"],
            supabase_client=client,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Prospecting failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Prospecting failed: {str(exc)}",
        ) from exc

    return ProspectingResponse(
        message=f"Prospecting completed for '{body.search_term}' in '{body.location}'",
        new_prospects_found=result["new_prospects_found"],
        skipped_duplicates=result["skipped_duplicates"],
    )


# --------------------------------------------------------------------------
# GET /api/v1/prospects
# --------------------------------------------------------------------------

@router.get("/prospects", response_model=list[ProspectResponse])
async def list_prospects(
    status_filter: Optional[str] = Query(None, alias="status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    user: dict = Depends(get_current_user),
):
    """List the authenticated user's prospects, optionally filtered by status."""
    client = get_user_supabase_client(user["token"])
    query = (
        client.table("prospects")
        .select("*")
        .eq("user_id", user["id"])
        .order("created_at", desc=True)
        .range(offset, offset + limit - 1)
    )
    if status_filter:
        query = query.eq("status", status_filter)

    result = query.execute()
    return result.data


# --------------------------------------------------------------------------
# GET /api/v1/prospects/{prospect_id}
# --------------------------------------------------------------------------

@router.get("/prospects/{prospect_id}", response_model=ProspectResponse)
async def get_prospect(
    prospect_id: UUID,
    user: dict = Depends(get_current_user),
):
    """Get a single prospect by ID."""
    return _get_prospect_or_404(prospect_id, user)


# --------------------------------------------------------------------------
# POST /api/v1/prospects/{prospect_id}/generate-prompt
# --------------------------------------------------------------------------

@router.post("/prospects/{prospect_id}/generate-prompt", response_model=GeneratePromptResponse)
async def generate_prompt(
    prospect_id: UUID,
    user: dict = Depends(get_current_user),
):
    """Enrich a prospect and generate the web-creation prompt via LLM."""
    prospect = _get_prospect_or_404(prospect_id, user)

    if prospect["status"] != "new":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Invalid status transition: prospect is currently '{prospect['status']}', expected 'new'",
        )

    # Immediately set status to 'enriching' for UI feedback
    _update_prospect(prospect_id, user, {"status": "enriching"})

    try:
        enrichment = await enrich_and_generate_prompt(prospect)

        data_quality_score = enrichment.get("data_quality_score", 0)
        sources_used = enrichment.get("sources_used", [])

        warning = None
        update_payload: dict = {
            "enriched_data": enrichment["enriched_data"],
            "generated_prompt": enrichment["generated_prompt"],
            "contact_email": enrichment.get("contact_email"),
            "photo_urls": enrichment.get("photo_urls"),
            "visual_analysis": enrichment.get("visual_analysis"),
            "data_quality_score": data_quality_score,
            "sources_used": sources_used,
            "status": "prompt_generated",
        }

        if data_quality_score < 40:
            warning = "Solo se encontraron datos básicos. La demo puede ser genérica."
            update_payload["status_message"] = warning

        updated = _update_prospect(prospect_id, user, update_payload)

        return GeneratePromptResponse(
            prospect=ProspectResponse(**updated),
            data_quality_score=data_quality_score,
            sources_used=sources_used,
            warning=warning,
        )
    except Exception as exc:
        logger.exception("Enrichment failed for prospect %s", prospect_id)
        error_record = _update_prospect(prospect_id, user, {
            "status": "error",
            "status_message": f"Enrichment failed: {str(exc)[:500]}",
        })
        return GeneratePromptResponse(
            prospect=ProspectResponse(**error_record),
            data_quality_score=0,
            sources_used=[],
            warning=f"Enrichment failed: {str(exc)[:200]}",
        )


# --------------------------------------------------------------------------
# POST /api/v1/prospects/{prospect_id}/upload-html
# --------------------------------------------------------------------------

@router.post("/prospects/{prospect_id}/upload-html", response_model=ProspectResponse)
async def upload_html(
    prospect_id: UUID,
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    """Upload an HTML demo file to Supabase Storage and record the public URL."""
    prospect = _get_prospect_or_404(prospect_id, user)

    if prospect["status"] != "prompt_generated":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Invalid status transition: prospect is currently '{prospect['status']}', expected 'prompt_generated'",
        )

    content = await file.read()
    storage_path = f"{prospect_id}/index.html"

    # Use admin client (SERVICE_KEY) for storage operations (bypasses RLS)
    admin = get_supabase_admin_client()

    try:
        # Remove existing file if present (idempotent re-upload)
        try:
            admin.storage.from_("demos").remove([storage_path])
        except Exception:
            pass  # File may not exist yet

        admin.storage.from_("demos").upload(
            path=storage_path,
            file=content,
            file_options={"content-type": "text/html", "upsert": "true"},
        )
    except Exception as exc:
        logger.exception("Storage upload failed for prospect %s", prospect_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload demo HTML: {str(exc)}",
        ) from exc

    # Build the public URL
    public_url_resp = admin.storage.from_("demos").get_public_url(storage_path)
    demo_url = public_url_resp if isinstance(public_url_resp, str) else str(public_url_resp)

    updated = _update_prospect(prospect_id, user, {
        "demo_url": demo_url,
        "status": "demo_uploaded",
    })
    return updated


# --------------------------------------------------------------------------
# POST /api/v1/prospects/{prospect_id}/send-email
# --------------------------------------------------------------------------

@router.post("/prospects/{prospect_id}/send-email", response_model=EmailSentResponse)
async def send_email(
    prospect_id: UUID,
    user: dict = Depends(get_current_user),
):
    """Generate a cold email via LLM and send it through Resend."""
    prospect = _get_prospect_or_404(prospect_id, user)

    if prospect["status"] != "demo_uploaded":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Invalid status transition: prospect is currently '{prospect['status']}', expected 'demo_uploaded'",
        )

    contact_email = prospect.get("contact_email")
    if not contact_email:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Prospect has no contact_email. Add one before sending outreach.",
        )

    try:
        email_id = await generate_and_send_email(prospect)
        _update_prospect(prospect_id, user, {"status": "contacted"})
        return EmailSentResponse(
            message=f"Email sent to {contact_email}",
            email_id=email_id,
        )
    except Exception as exc:
        logger.exception("Outreach failed for prospect %s", prospect_id)
        _update_prospect(prospect_id, user, {
            "status": "error",
            "status_message": f"Email sending failed: {str(exc)[:500]}",
        })
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send email: {str(exc)}",
        ) from exc


# --------------------------------------------------------------------------
# DELETE /api/v1/prospects/{prospect_id}
# --------------------------------------------------------------------------

@router.delete("/prospects/{prospect_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_prospect(
    prospect_id: UUID,
    user: dict = Depends(get_current_user),
):
    """Delete a prospect and its demo file from storage (if any)."""
    prospect = _get_prospect_or_404(prospect_id, user)

    # Clean up storage if a demo was uploaded
    if prospect.get("demo_url"):
        try:
            admin = get_supabase_admin_client()
            admin.storage.from_("demos").remove([f"{prospect_id}/index.html"])
        except Exception as exc:
            logger.warning("Failed to delete demo file for %s: %s", prospect_id, exc)

    client = get_user_supabase_client(user["token"])
    client.table("prospects").delete().eq("id", str(prospect_id)).eq("user_id", user["id"]).execute()
    return None
