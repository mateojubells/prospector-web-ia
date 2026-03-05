"""
Advanced web scraper — multi-source data collection for business enrichment.
Uses httpx + BeautifulSoup. Every function is async, has timeout handling,
and returns empty data on failure (never crashes).
"""

from __future__ import annotations

import asyncio
import logging
import re
from urllib.parse import quote_plus, unquote

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
}

_PLACES_BASE = "https://places.googleapis.com/v1/places"


# ---------------------------------------------------------------------------
# Google Maps Places API (New) helpers
# ---------------------------------------------------------------------------

async def get_google_reviews_full(place_id: str, api_key: str) -> list[dict]:
    """Fetch up to 5 reviews from Google Maps Places API (New)."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{_PLACES_BASE}/{place_id}",
                headers={
                    "X-Goog-Api-Key": api_key,
                    "X-Goog-FieldMask": "reviews,rating,userRatingCount",
                },
            )
            if resp.status_code != 200:
                logger.warning("Places reviews API returned %s", resp.status_code)
                return []
            data = resp.json()
            reviews_raw = data.get("reviews", [])
            reviews: list[dict] = []
            for r in reviews_raw[:5]:
                reviews.append({
                    "author": r.get("authorAttribution", {}).get("displayName", "Anónimo"),
                    "text": r.get("text", {}).get("text", ""),
                    "rating": r.get("rating", 0),
                    "time": r.get("relativePublishTimeDescription", ""),
                })
            return reviews
    except Exception as exc:
        logger.warning("get_google_reviews_full failed: %s", exc)
        return []


async def get_place_photos_urls(
    place_id: str, api_key: str, max_photos: int = 8
) -> list[str]:
    """Get downloadable photo URLs from Google Maps Places API (New)."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{_PLACES_BASE}/{place_id}",
                headers={
                    "X-Goog-Api-Key": api_key,
                    "X-Goog-FieldMask": "photos",
                },
            )
            if resp.status_code != 200:
                logger.warning("Places photos API returned %s", resp.status_code)
                return []
            data = resp.json()
            photos = data.get("photos", [])
            urls: list[str] = []
            for photo in photos[:max_photos]:
                name = photo.get("name")
                if name:
                    url = (
                        f"https://places.googleapis.com/v1/{name}/media"
                        f"?maxHeightPx=800&key={api_key}"
                    )
                    urls.append(url)
            return urls
    except Exception as exc:
        logger.warning("get_place_photos_urls failed: %s", exc)
        return []


async def get_place_attributes(place_id: str, api_key: str) -> dict:
    """Fetch extra attributes (hours, price level, etc.) from Places API."""
    try:
        field_mask = (
            "regularOpeningHours,priceLevel,delivery,dineIn,"
            "reservable,servesVegetarianFood,accessibilityOptions,paymentOptions"
        )
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                f"{_PLACES_BASE}/{place_id}",
                headers={
                    "X-Goog-Api-Key": api_key,
                    "X-Goog-FieldMask": field_mask,
                },
            )
            if resp.status_code != 200:
                logger.warning("Places attributes API returned %s", resp.status_code)
                return {}
            data = resp.json()
            return {
                "opening_hours": data.get("regularOpeningHours", {}),
                "price_level": data.get("priceLevel"),
                "delivery": data.get("delivery"),
                "dine_in": data.get("dineIn"),
                "reservable": data.get("reservable"),
                "serves_vegetarian": data.get("servesVegetarianFood"),
                "accessibility": data.get("accessibilityOptions", {}),
                "payment_options": data.get("paymentOptions", {}),
            }
    except Exception as exc:
        logger.warning("get_place_attributes failed: %s", exc)
        return {}


# ---------------------------------------------------------------------------
# Social media discovery
# ---------------------------------------------------------------------------

async def search_social_profiles(business_name: str, city: str) -> dict:
    """Discover Instagram & Facebook profiles via Google search."""
    result: dict = {"instagram": {}, "facebook": {}}
    try:
        query = f'"{business_name}" "{city}" (instagram OR facebook)'
        async with httpx.AsyncClient(
            timeout=10.0, follow_redirects=True, headers=_HEADERS
        ) as client:
            resp = await client.get(
                "https://www.google.com/search",
                params={"q": query, "num": 10, "hl": "es"},
            )
            if resp.status_code != 200:
                return result
            soup = BeautifulSoup(resp.text, "lxml")

            ig_url: str | None = None
            fb_url: str | None = None

            for link_tag in soup.find_all("a", href=True):
                href: str = link_tag["href"]
                if "/url?q=" in href:
                    href = unquote(href.split("/url?q=")[1].split("&")[0])
                if "instagram.com/" in href and not ig_url:
                    ig_url = href
                elif "facebook.com/" in href and not fb_url:
                    fb_url = href

            # Fetch profile meta for Instagram
            if ig_url:
                info = await _fetch_profile_meta(client, ig_url)
                username_match = re.search(r"instagram\.com/([^/?#]+)", ig_url)
                result["instagram"] = {
                    "url": ig_url,
                    "bio": info.get("description", ""),
                    "username": f"@{username_match.group(1)}" if username_match else "",
                }

            # Fetch profile meta for Facebook
            if fb_url:
                info = await _fetch_profile_meta(client, fb_url)
                result["facebook"] = {
                    "url": fb_url,
                    "description": info.get("description", ""),
                }

    except Exception as exc:
        logger.warning("search_social_profiles failed: %s", exc)

    return result


async def _fetch_profile_meta(client: httpx.AsyncClient, url: str) -> dict:
    """Fetch <title> and <meta description> from a URL."""
    try:
        resp = await client.get(url, timeout=8.0)
        if resp.status_code != 200:
            return {}
        soup = BeautifulSoup(resp.text, "lxml")
        title_tag = soup.find("title")
        meta_desc = soup.find("meta", attrs={"name": "description"}) or soup.find(
            "meta", attrs={"property": "og:description"}
        )
        return {
            "title": title_tag.get_text(strip=True) if title_tag else "",
            "description": meta_desc["content"] if meta_desc and meta_desc.get("content") else "",
        }
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Booking platforms discovery
# ---------------------------------------------------------------------------

async def search_booking_platforms(business_name: str, city: str) -> dict:
    """Search Treatwell, Booksy, and Fresha for the business."""
    platforms = {
        "treatwell": f'"{business_name}" site:treatwell.es',
        "booksy": f'"{business_name}" site:booksy.com',
        "fresha": f'"{business_name}" site:fresha.com',
    }
    results: dict = {}

    try:
        async with httpx.AsyncClient(
            timeout=10.0, follow_redirects=True, headers=_HEADERS
        ) as client:
            for platform, query in platforms.items():
                try:
                    resp = await client.get(
                        "https://www.google.com/search",
                        params={"q": query, "num": 3, "hl": "es"},
                    )
                    if resp.status_code != 200:
                        continue

                    soup = BeautifulSoup(resp.text, "lxml")
                    platform_url: str | None = None

                    for link_tag in soup.find_all("a", href=True):
                        href: str = link_tag["href"]
                        if "/url?q=" in href:
                            href = unquote(href.split("/url?q=")[1].split("&")[0])
                        domain_map = {
                            "treatwell": "treatwell.es",
                            "booksy": "booksy.com",
                            "fresha": "fresha.com",
                        }
                        if domain_map[platform] in href:
                            platform_url = href
                            break

                    if platform_url:
                        services = await _scrape_services_from_platform(
                            client, platform_url
                        )
                        results[platform] = {
                            "url": platform_url,
                            "services": services,
                        }

                except Exception as exc:
                    logger.debug("Booking search for %s failed: %s", platform, exc)

    except Exception as exc:
        logger.warning("search_booking_platforms failed: %s", exc)

    return results


async def _scrape_services_from_platform(
    client: httpx.AsyncClient, url: str
) -> list[dict]:
    """Extract service names and prices from a booking platform page."""
    services: list[dict] = []
    try:
        resp = await client.get(url, timeout=8.0)
        if resp.status_code != 200:
            return services
        soup = BeautifulSoup(resp.text, "lxml")
        text = soup.get_text(separator="\n")

        # Look for lines containing a price pattern near service text
        lines = text.split("\n")
        price_pattern = re.compile(r"(\d+[.,]?\d*)\s*€")
        for i, line in enumerate(lines):
            line = line.strip()
            match = price_pattern.search(line)
            if match and len(line) < 200:
                # Try to separate service name from price
                price_text = match.group(0)
                service_name = line[: match.start()].strip().rstrip("-–:").strip()
                if not service_name and i > 0:
                    service_name = lines[i - 1].strip()
                if service_name and len(service_name) > 2:
                    services.append({
                        "name": service_name[:100],
                        "price": f"desde {price_text}" if "desde" not in line.lower() else price_text,
                    })
            if len(services) >= 15:
                break

    except Exception as exc:
        logger.debug("_scrape_services_from_platform failed: %s", exc)

    return services


# ---------------------------------------------------------------------------
# Own website scraping
# ---------------------------------------------------------------------------

async def scrape_own_website(website_url: str) -> dict:
    """Scrape the business's own website for supplementary info."""
    result: dict = {
        "title": "",
        "description": "",
        "headings": [],
        "prices_found": [],
        "social_links": [],
    }

    if not website_url:
        return result

    try:
        async with httpx.AsyncClient(
            timeout=8.0, follow_redirects=True, headers=_HEADERS
        ) as client:
            resp = await client.get(website_url)
            if resp.status_code != 200:
                return result

            soup = BeautifulSoup(resp.text, "lxml")

            # Title
            title_tag = soup.find("title")
            if title_tag:
                result["title"] = title_tag.get_text(strip=True)

            # Meta description
            meta_desc = soup.find("meta", attrs={"name": "description"})
            if meta_desc and meta_desc.get("content"):
                result["description"] = meta_desc["content"]

            # Headings
            headings: list[str] = []
            for tag in ("h1", "h2", "h3"):
                for el in soup.find_all(tag):
                    txt = el.get_text(strip=True)
                    if txt:
                        headings.append(txt)
            result["headings"] = headings[:20]

            # Prices
            full_text = soup.get_text(separator=" ")
            price_pattern = re.compile(
                r"(?:desde\s+)?\d+[.,]?\d*\s*€|\d+[.,]?\d*\s*euros",
                re.IGNORECASE,
            )
            result["prices_found"] = price_pattern.findall(full_text)[:15]

            # Social links (usually in footer)
            social_domains = (
                "instagram.com",
                "facebook.com",
                "twitter.com",
                "tiktok.com",
                "youtube.com",
                "linkedin.com",
            )
            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"]
                for domain in social_domains:
                    if domain in href and href not in result["social_links"]:
                        result["social_links"].append(href)

    except Exception as exc:
        logger.warning("scrape_own_website failed for %s: %s", website_url, exc)

    return result
