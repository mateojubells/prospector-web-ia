"""
Image analyzer — downloads Google Maps photos and uses GitHub Models (gpt-4o)
with vision to extract visual branding information from a business.
"""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import re

import httpx
from azure.ai.inference.models import (
    ImageContentItem,
    ImageUrl,
    SystemMessage,
    TextContentItem,
    UserMessage,
)

logger = logging.getLogger(__name__)

_NULL_ANALYSIS: dict = {
    "colors_real": None,
    "decoration_style": None,
    "atmosphere": None,
    "services_visible": None,
    "target_clientele": None,
    "price_perception": None,
    "unique_elements": None,
    "facilities_quality": None,
    "visual_summary": None,
}


# ---------------------------------------------------------------------------
# Download images
# ---------------------------------------------------------------------------

async def download_images(urls: list[str], max_images: int = 6) -> list[bytes]:
    """Download up to *max_images* in parallel, filtering out tiny placeholders."""

    async def _fetch_one(client: httpx.AsyncClient, url: str) -> bytes | None:
        try:
            resp = await client.get(url, follow_redirects=True, timeout=10.0)
            if resp.status_code == 200 and len(resp.content) > 5_000:
                return resp.content
        except Exception as exc:
            logger.debug("Image download failed (%s): %s", url[:80], exc)
        return None

    results: list[bytes] = []
    async with httpx.AsyncClient() as client:
        tasks = [_fetch_one(client, u) for u in urls[:max_images]]
        raw = await asyncio.gather(*tasks, return_exceptions=True)
        for item in raw:
            if isinstance(item, bytes):
                results.append(item)

    return results


# ---------------------------------------------------------------------------
# Vision analysis via GitHub Models (gpt-4o)
# ---------------------------------------------------------------------------

async def analyze_business_images(
    image_bytes_list: list[bytes],
    gh_client,
) -> dict:
    """
    Send all images to gpt-4o in a single multi-image message and return
    structured visual analysis.  ``gh_client`` is a ``ChatCompletionsClient``.
    """

    if not image_bytes_list:
        return dict(_NULL_ANALYSIS)

    system_prompt = (
        "Eres un experto en diseño visual y branding. Analiza las imágenes de un negocio local "
        "y extrae información específica para diseñar su website. Responde ÚNICAMENTE con JSON válido."
    )

    user_text = (
        "Analiza estas fotos de un negocio local. Extrae:\n"
        "1. Paleta de colores dominante del local (hexadecimales reales que ves)\n"
        "2. Estilo de decoración y ambiente\n"
        "3. Tipo de servicios que se ven realizados\n"
        "4. Tipo de clientela visible\n"
        "5. Nivel de precio percibido (económico/medio/premium)\n"
        "6. Elementos únicos o llamativos del local\n"
        "7. Calidad general de las instalaciones\n\n"
        "Responde con este JSON exacto:\n"
        "{\n"
        '  "colors_real": ["#hex1", "#hex2", "#hex3"],\n'
        '  "decoration_style": "descripción del estilo",\n'
        '  "atmosphere": "íntimo/familiar/moderno/vintage/lujoso",\n'
        '  "services_visible": ["servicio1", "servicio2"],\n'
        '  "target_clientele": "descripción del tipo de cliente",\n'
        '  "price_perception": "económico/medio/premium",\n'
        '  "unique_elements": ["elemento1", "elemento2"],\n'
        '  "facilities_quality": "básico/cuidado/excelente",\n'
        '  "visual_summary": "párrafo de 2-3 frases describiendo el local"\n'
        "}"
    )

    # Build content parts: images first, then the analysis request text
    content_parts: list = []
    for img_bytes in image_bytes_list:
        b64 = base64.b64encode(img_bytes).decode("utf-8")
        content_parts.append(
            ImageContentItem(
                image_url=ImageUrl(url=f"data:image/jpeg;base64,{b64}")
            )
        )
    content_parts.append(TextContentItem(text=user_text))

    try:
        from app.config import settings

        response = gh_client.complete(
            model=settings.github_model,
            messages=[
                SystemMessage(content=system_prompt),
                UserMessage(content=content_parts),
            ],
            temperature=0.3,
        )
        raw = response.choices[0].message.content.strip()
        # Strip markdown fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw)
        raw = re.sub(r"\s*```$", "", raw)
        parsed = json.loads(raw)
        return parsed
    except Exception as exc:
        logger.error("analyze_business_images failed: %s", exc)
        return dict(_NULL_ANALYSIS)
