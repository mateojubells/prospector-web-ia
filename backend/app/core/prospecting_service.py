"""
Prospecting service — searches Google Maps Places API (New) for local businesses
without a proper website and inserts qualified leads into Supabase.
"""

from __future__ import annotations

import logging
from urllib.parse import urlparse

import httpx
from fastapi import HTTPException

from app.config import settings

logger = logging.getLogger(__name__)

# Domains that count as "no real website" when found in the website field
_DIRECTORY_DOMAINS = {
    "facebook.com",
    "www.facebook.com",
    "instagram.com",
    "www.instagram.com",
    "yelp.com",
    "www.yelp.com",
    "tripadvisor.com",
    "www.tripadvisor.com",
    "tripadvisor.es",
    "www.tripadvisor.es",
    "google.com",
    "www.google.com",
    "maps.google.com",
    "business.google.com",
    "twitter.com",
    "www.twitter.com",
    "x.com",
    "www.x.com",
}

# New Places API URLs
PLACES_TEXT_SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
PLACE_DETAILS_URL = "https://places.googleapis.com/v1/places"


def _is_qualified_lead(place_details: dict) -> bool:
    """
    A lead is qualified when:
    - It has no website at all, OR
    - Its website domain belongs to a generic directory / social network.
    """
    website = (place_details.get("website") or "").strip()
    if not website:
        return True

    try:
        domain = urlparse(website).netloc.lower()
        if domain in _DIRECTORY_DOMAINS:
            return True
    except Exception:
        return True  # Malformed URL ⇒ treat as no website

    return False


async def _fetch_place_details(place_id: str, client: httpx.AsyncClient) -> dict:
    """Fetch detailed info for a single place from Google Maps Places API (New)."""
    headers = {
        "X-Goog-Api-Key": settings.google_maps_api_key,
        "X-Goog-FieldMask": "id,displayName,formattedAddress,websiteUri,nationalPhoneNumber,internationalPhoneNumber,rating,userRatingCount",
    }
    
    url = f"{PLACE_DETAILS_URL}/{place_id}"
    resp = await client.get(url, headers=headers)
    
    if resp.status_code != 200:
        logger.warning("Place Details API returned status=%s for place_id=%s", resp.status_code, place_id)
        return {}
    
    data = resp.json()
    
    # Transform new API response to match legacy format for compatibility
    return {
        "website": data.get("websiteUri"),
        "formatted_phone_number": data.get("nationalPhoneNumber"),
        "international_phone_number": data.get("internationalPhoneNumber"),
        "name": data.get("displayName", {}).get("text") if isinstance(data.get("displayName"), dict) else data.get("displayName"),
        "formatted_address": data.get("formattedAddress"),
    }


async def run_prospecting(
    search_term: str,
    location: str,
    max_results: int,
    user_id: str,
    supabase_client,
) -> dict:
    """
    Run the prospecting pipeline:
    1. Text Search on Google Maps Places API (New)
    2. Fetch details for each result
    3. Qualify leads (no real website)
    4. Upsert qualified leads into Supabase

    Returns {"new_prospects_found": int, "skipped_duplicates": int}
    """

    new_count = 0
    skipped_count = 0
    all_results: list[dict] = []

    async with httpx.AsyncClient(timeout=30.0) as http:
        # ------- Text Search (paginated) -------
        query = f"{search_term} en {location}"
        headers = {
            "X-Goog-Api-Key": settings.google_maps_api_key,
            "X-Goog-FieldMask": "places.id,places.displayName,places.formattedAddress,places.websiteUri,places.nationalPhoneNumber,places.internationalPhoneNumber,places.rating,places.userRatingCount,nextPageToken",
            "Content-Type": "application/json",
        }

        body = {
            "textQuery": query,
            "pageSize": min(max_results, 20),  # Max 20 per page in new API
        }
        
        page_token = None

        while len(all_results) < max_results:
            if page_token:
                body["pageToken"] = page_token
            
            resp = await http.post(PLACES_TEXT_SEARCH_URL, headers=headers, json=body)
            
            if resp.status_code != 200:
                error_data = resp.json() if resp.content else {}
                error_msg = error_data.get("error", {}).get("message", f"HTTP {resp.status_code}")
                raise HTTPException(status_code=500, detail=f"Google Maps API error: {error_msg}")

            data = resp.json()
            places = data.get("places", [])
            
            if not places:
                break

            # Transform new API format to legacy format for compatibility
            for place in places:
                transformed = {
                    "place_id": place.get("id"),
                    "name": place.get("displayName", {}).get("text") if isinstance(place.get("displayName"), dict) else place.get("displayName"),
                    "formatted_address": place.get("formattedAddress"),
                    "rating": place.get("rating"),
                    "user_ratings_total": place.get("userRatingCount"),
                    "website": place.get("websiteUri"),
                    "formatted_phone_number": place.get("nationalPhoneNumber"),
                    "international_phone_number": place.get("internationalPhoneNumber"),
                }
                all_results.append(transformed)

            page_token = data.get("nextPageToken")
            if not page_token or len(all_results) >= max_results:
                break

            # Small delay between pages
            import asyncio
            await asyncio.sleep(1)

        # Trim to max_results
        all_results = all_results[:max_results]

        # ------- Process each result -------
        for place in all_results:
            place_id = place.get("place_id")
            if not place_id:
                continue

            # For new API, we already have the details from text search
            # But we'll keep the structure compatible
            merged = place

            if not _is_qualified_lead(merged):
                continue

            # Build the record to insert
            record = {
                "user_id": user_id,
                "gmaps_place_id": place_id,
                "name": merged.get("name", "Sin nombre"),
                "address": merged.get("formatted_address"),
                "phone": merged.get("formatted_phone_number") or merged.get("international_phone_number"),
                "website": merged.get("website"),
                "google_rating": merged.get("rating"),
                "google_reviews_count": merged.get("user_ratings_total"),
                "gmaps_data": merged,
                "status": "new",
            }

            try:
                result = (
                    supabase_client.table("prospects")
                    .upsert(record, on_conflict="user_id,gmaps_place_id", ignore_duplicates=True)
                    .execute()
                )
                # If data was returned ⇒ it was an actual insert (not a duplicate skip)
                if result.data and len(result.data) > 0:
                    new_count += 1
                else:
                    skipped_count += 1
            except Exception as exc:
                logger.error("Failed to upsert prospect %s: %s", place_id, exc)
                skipped_count += 1

    return {"new_prospects_found": new_count, "skipped_duplicates": skipped_count}
