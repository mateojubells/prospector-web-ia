"""
Enrichment service — deep multi-source investigation of each prospect,
visual analysis via gpt-4o vision, and detailed web-prompt generation.

v3: Stitch MCP aware prompt generation. The generated_prompt is now
structured in TWO PARTS:
  - Part A: Instructions for Claude + Stitch MCP (Antigravity) to generate
    each landing page section as a Stitch screen and then assemble the HTML.
  - Part B: Fallback plain-HTML prompt for when Stitch MCP is not available.
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
from typing import Any

from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.core.credentials import AzureKeyCredential

from app.config import settings
from app.core.web_scraper_advanced import (
    get_google_reviews_full,
    get_place_attributes,
    get_place_photos_urls,
    scrape_own_website,
    search_booking_platforms,
    search_social_profiles,
)
from app.core.image_analyzer import analyze_business_images, download_images

logger = logging.getLogger(__name__)

_GITHUB_MODELS_ENDPOINT = "https://models.inference.ai.azure.com"


# --------------------------------------------------------------------------
# Helper: build a GitHub Models chat client
# --------------------------------------------------------------------------

def _get_gh_client() -> ChatCompletionsClient:
    return ChatCompletionsClient(
        endpoint=_GITHUB_MODELS_ENDPOINT,
        credential=AzureKeyCredential(settings.github_token),
    )


def _safe(result: Any, fallback: Any = None) -> Any:
    """Return *fallback* if *result* is an Exception (from asyncio.gather)."""
    return fallback if isinstance(result, BaseException) else result


def _llm_call(
    client: ChatCompletionsClient,
    system: str,
    user: str,
    temperature: float = 0.3,
) -> str:
    """Single chat-completion call with markdown-fence stripping."""
    response = client.complete(
        model=settings.github_model,
        messages=[
            SystemMessage(content=system),
            UserMessage(content=user),
        ],
        temperature=temperature,
    )
    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)
    return raw


# --------------------------------------------------------------------------
# Phase 3 — Consolidation with LLM (unchanged from v2)
# --------------------------------------------------------------------------

def _consolidate_enriched_data(
    prospect: dict,
    reviews: list[dict],
    attributes: dict,
    social: dict,
    booking: dict,
    own_website: dict,
    visual_analysis: dict,
    client: ChatCompletionsClient,
) -> dict:
    """Call LLM to merge all raw data into a single structured enriched JSON."""

    system_prompt = (
        "Eres un analista de negocios especializado en marketing local. "
        "Recibes datos en bruto de múltiples fuentes sobre un negocio local. "
        "Tu tarea es consolidarlos en un JSON estructurado, priorizando datos REALES sobre inferidos. "
        "Marca cada dato con su fuente: 'google_maps', 'instagram', 'treatwell', 'web_propia', 'vision_ai', 'inferido'. "
        "Responde ÚNICAMENTE con JSON válido."
    )

    gmaps = prospect.get("gmaps_data") or {}
    user_content = (
        f"=== DATOS DE GOOGLE MAPS ===\n"
        f"Nombre: {gmaps.get('name', prospect.get('name', ''))}\n"
        f"Dirección: {gmaps.get('formatted_address', prospect.get('address', ''))}\n"
        f"Teléfono: {gmaps.get('formatted_phone_number', prospect.get('phone', ''))}\n"
        f"Web: {gmaps.get('website', prospect.get('website', ''))}\n"
        f"Rating: {gmaps.get('rating', '')} ({gmaps.get('user_ratings_total', 0)} reseñas)\n"
        f"Atributos extra: {json.dumps(attributes, ensure_ascii=False, default=str)}\n\n"
        f"=== RESEÑAS REALES (Google Maps) ===\n"
        f"{json.dumps(reviews, ensure_ascii=False)}\n\n"
        f"=== REDES SOCIALES ENCONTRADAS ===\n"
        f"{json.dumps(social, ensure_ascii=False)}\n\n"
        f"=== PLATAFORMAS DE RESERVA ===\n"
        f"{json.dumps(booking, ensure_ascii=False)}\n\n"
        f"=== WEB PROPIA DEL NEGOCIO ===\n"
        f"{json.dumps(own_website, ensure_ascii=False)}\n\n"
        f"=== ANÁLISIS VISUAL (fotos del local) ===\n"
        f"{json.dumps(visual_analysis, ensure_ascii=False)}\n\n"
        "Consolida TODOS estos datos en el siguiente JSON. Usa datos REALES siempre que estén disponibles. "
        "Solo infiere lo que no puedas obtener de las fuentes. Calcula data_quality_score (0-100) "
        "basándote en cuántos datos son reales vs inferidos.\n\n"
        "JSON de salida (estructura EXACTA):\n"
        "{\n"
        '  "business_identity": {\n'
        '    "name": "nombre real",\n'
        '    "tagline": "eslogan si encontrado, null si no",\n'
        '    "story": "historia del negocio si detectada",\n'
        '    "owner_info": "información del propietario si disponible"\n'
        "  },\n"
        '  "visual_identity": {\n'
        '    "colors_real": ["#hex1", "#hex2"],\n'
        '    "colors_source": "vision_ai | inferido",\n'
        '    "decoration_style": "descripción",\n'
        '    "atmosphere": "íntimo/moderno/etc",\n'
        '    "price_perception": "económico/medio/premium"\n'
        "  },\n"
        '  "services_real": [\n'
        '    {"name": "nombre", "price": "precio o rango", "source": "treatwell/booksy/web_propia/inferido"}\n'
        "  ],\n"
        '  "reviews_data": {\n'
        '    "rating": 4.8,\n'
        '    "total": 127,\n'
        '    "top_keywords": ["keyword1"],\n'
        '    "real_reviews": [{"author": "nombre", "text": "texto", "rating": 5}]\n'
        "  },\n"
        '  "contact_real": {\n'
        '    "phone": "número real",\n'
        '    "email": "email si encontrado",\n'
        '    "address": "dirección completa",\n'
        '    "hours": {},\n'
        '    "booking_url": "URL de reserva",\n'
        '    "instagram_url": "URL real",\n'
        '    "instagram_username": "@usuario",\n'
        '    "facebook_url": "URL real"\n'
        "  },\n"
        '  "target_audience": {\n'
        '    "description": "descripción del cliente ideal",\n'
        '    "age_range": "rango de edad estimado",\n'
        '    "characteristics": ["característica1"]\n'
        "  },\n"
        '  "differentiators": ["diferenciador real 1"],\n'
        '  "data_quality_score": 85\n'
        "}"
    )

    raw = _llm_call(client, system_prompt, user_content, temperature=0.3)

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        logger.warning("Consolidation LLM returned invalid JSON, retrying…")
        raw2 = _llm_call(client, system_prompt, user_content, temperature=0.2)
        try:
            return json.loads(raw2)
        except json.JSONDecodeError as exc:
            logger.error("Consolidation LLM failed twice: %s", exc)
            raise RuntimeError(
                "LLM failed to produce valid enriched JSON after 2 attempts"
            ) from exc


# --------------------------------------------------------------------------
# Phase 4 — Web-prompt generation (Stitch MCP + Antigravity workflow)
# --------------------------------------------------------------------------
#
# Tool reference (stitch-mcp / stitch-mcp-auto, confirmed Jan 2026):
#
#   Core Stitch tools:
#     create_project              → creates workspace, returns projectId
#     generate_screen_from_text   → generates a new screen via Gemini
#     generate_screen_with_context→ generates a screen passing design DNA
#     extract_design_context      → returns Design DNA (colors, fonts, layout)
#     fetch_screen_code           → downloads raw HTML/CSS of a screen
#     fetch_screen_image          → downloads hi-res PNG screenshot (base64)
#     generate_design_tokens      → exports CSS variables / Tailwind config
#     list_screens                → lists all screens in a project
#     get_screen                  → metadata for a screen
#
#   Antigravity tools (stitch-mcp-auto, requires separate OAuth):
#     check_antigravity_auth      → verifies Antigravity OAuth status
#     generate_asset              → generates logo / icon / hero / illustration
#                                   via Gemini 3 Pro image generation
#
#   Orchestration shortcut (stitch-mcp-auto):
#     /design-full "<prompt>"     → auto-generates assets via Antigravity
#                                   then builds the full UI in one pass
# --------------------------------------------------------------------------

def _generate_web_prompt(enriched_data: dict, client: ChatCompletionsClient) -> str:
    """
    Generate a two-part prompt for the Stitch MCP + Antigravity workflow.

    PART A — Stitch MCP + Antigravity (primary):
      Step 1  check_antigravity_auth          verify image-gen is available
      Step 2  create_project                  create workspace for this business
      Step 3  generate_asset x2              logo + hero image via Antigravity
      Step 4  generate_screen_from_text      Hero screen  →  defines Design DNA
      Step 5  extract_design_context         capture Design DNA from Hero
      Step 6  generate_screen_with_context x4 Servicios, Reseñas, Galería, Contacto
      Step 7  generate_design_tokens         export CSS variables
      Step 8  fetch_screen_code x5           download HTML/CSS per screen
      Step 9  Assemble                       merge into one self-contained .html

    PART B — Fallback plain-HTML (if Stitch MCP unavailable):
      Hyper-detailed direct prompt with all real business data embedded.
    """

    system_prompt = (
        "Eres un experto en diseño web, copywriting para negocios locales y en el uso "
        "del MCP de Google Stitch con Antigravity para generar landing pages profesionales.\n\n"
        "Tu tarea es generar un prompt operativo en español para Claude "
        "(que tiene el MCP de Stitch activo en Antigravity). "
        "El prompt debe estructurarse en DOS PARTES con títulos claros.\n\n"
        "════════════════════════════════════════════════════════\n"
        "PARTE A — WORKFLOW STITCH MCP + ANTIGRAVITY (ruta principal)\n"
        "════════════════════════════════════════════════════════\n\n"
        "Instrucciones exactas herramienta por herramienta:\n\n"
        "PASO 1 — Verificar Antigravity\n"
        "  Llama a `check_antigravity_auth`.\n"
        "  Si autenticado → continuar paso 2. Si no → saltar al paso 4.\n\n"
        "PASO 2 — Crear proyecto\n"
        "  Llama a `create_project` con name=\'[NOMBRE] Landing Page\'.\n"
        "  Guarda el projectId retornado.\n\n"
        "PASO 3 — Generar assets visuales con Antigravity\n"
        "  a) Logo: `generate_asset` tipo=\'logo\' con nombre del negocio, "
        "estilo visual del local y colores hex reales.\n"
        "  b) Hero image: `generate_asset` tipo=\'hero\' describiendo el ambiente "
        "real del local (decoración, luz, tipo de clientes).\n"
        "  Guarda URLs/base64 de los assets.\n\n"
        "PASO 4 — Generar pantalla HERO (define el sistema de diseño)\n"
        "  Llama a `generate_screen_from_text` con prompt que incluya:\n"
        "  - Nombre real y eslogan del negocio\n"
        "  - Colores EXACTOS del local (hexadecimales reales)\n"
        "  - Tipografía acorde al estilo visual del local\n"
        "  - Referencia a la imagen hero del paso 3\n"
        "  - CTA principal con texto y URL real de reservas\n"
        "  - Instrucción: diseño mobile-first, elegante, profesional\n"
        "  Guarda el screenId como heroScreenId.\n\n"
        "PASO 5 — Extraer Design DNA\n"
        "  Llama a `extract_design_context` con screenId=heroScreenId.\n"
        "  Guarda el design_context retornado íntegramente.\n"
        "  OBLIGATORIO pasar este contexto a todas las pantallas siguientes.\n\n"
        "PASO 6 — Generar secciones con design_context\n"
        "  Para cada sección usa `generate_screen_with_context` + design_context:\n\n"
        "  a) SERVICIOS: lista completa de servicios REALES con precios REALES, "
        "cards visuales por servicio, iconos representativos.\n"
        "  b) RESEÑAS: texto EXACTO de reseñas reales (nombre autor, estrellas), "
        "rating global y total de reseñas Google.\n"
        "  c) GALERÍA: grid con descripción de trabajos típicos del negocio, "
        "placeholders con captions reales del tipo de trabajo.\n"
        "  d) CONTACTO: teléfono + dirección + horarios REALES día a día, "
        "formulario de contacto, botón reserva con URL real, "
        "iconos Instagram/Facebook con links reales, embed Google Maps.\n\n"
        "PASO 7 — Exportar design tokens\n"
        "  Llama a `generate_design_tokens` con screenId=heroScreenId.\n"
        "  Guarda los CSS custom properties (variables).\n\n"
        "PASO 8 — Obtener HTML de cada pantalla\n"
        "  Llama a `fetch_screen_code` para heroScreenId, serviciosScreenId, "
        "reseñasScreenId, galeriaScreenId, contactoScreenId.\n\n"
        "PASO 9 — Ensamblar HTML final\n"
        "  Un único archivo .html con:\n"
        "  <head>: meta SEO reales (título, descripción, keywords negocio+ciudad), "
        "viewport, Google Fonts, design tokens del paso 7 como variables CSS.\n"
        "  <body>: nav fijo + hero + servicios + reseñas + galería + contacto + "
        "footer con redes reales.\n"
        "  <style>: CSS unificado + breakpoints mobile/tablet/desktop.\n"
        "  <script>: scroll suave, menú hamburguesa, IntersectionObserver animations.\n"
        "  Assets del paso 3 embebidos como base64.\n"
        "  El archivo debe abrirse sin servidor local.\n\n"
        "════════════════════════════════════════════════════════\n"
        "PARTE B — FALLBACK: HTML DIRECTO (sin Stitch MCP)\n"
        "════════════════════════════════════════════════════════\n\n"
        "Prompt directo para generar el HTML sin Stitch. EXTREMADAMENTE detallado: "
        "sin placeholders vacíos ni datos genéricos.\n\n"
        "REGLAS para AMBAS partes:\n"
        "- Colores: hexadecimales REALES del local. Si no detectados, derivar del tipo de negocio.\n"
        "- Testimonios: texto EXACTO de reseñas reales. Si no hay, crear testimonios CREÍBLES.\n"
        "- Servicios: precios y nombres REALES. Si no hay, rangos realistas para la zona.\n"
        "- URLs: Instagram, Facebook, reservas — las reales. Si no encontradas, usar \'#\'.\n"
        "- El resultado debe parecer la web REAL del negocio.\n\n"
        "Responde ÚNICAMENTE con el prompt completo (las dos partes). "
        "Sin explicaciones previas ni markdown extra."
    )

    identity = enriched_data.get("business_identity", {})
    visual = enriched_data.get("visual_identity", {})
    services = enriched_data.get("services_real", [])
    reviews = enriched_data.get("reviews_data", {})
    contact = enriched_data.get("contact_real", {})
    audience = enriched_data.get("target_audience", {})
    differentiators = enriched_data.get("differentiators", [])

    reviews_text = ""
    for r in reviews.get("real_reviews", [])[:3]:
        reviews_text += (
            f'  - "{r.get("text", "")}" '            f'— {r.get("author", "Anónimo")}, {r.get("rating", 5)}★\n'
        )

    services_text = ""
    for s in services[:10]:
        services_text += (
            f'  - {s.get("name", "")}: {s.get("price", "consultar")} '            f'(fuente: {s.get("source", "inferido")})\n'
        )

    colors_hex = ", ".join(visual.get("colors_real", []))
    hours = contact.get("hours", {})
    hours_text = (
        ", ".join(f"{k}: {v}" for k, v in hours.items()) if hours else "no disponible"
    )

    user_content = (
        "=== DATOS REALES DEL NEGOCIO ===\n\n"
        f"NOMBRE: {identity.get('name', '')}\n"
        f"ESLOGAN: {identity.get('tagline') or 'no encontrado'}\n"
        f"HISTORIA: {identity.get('story') or 'no disponible'}\n"
        f"PROPIETARIO/EQUIPO: {identity.get('owner_info') or 'no disponible'}\n\n"
        "IDENTIDAD VISUAL (fotos reales del local):\n"
        f"  Colores hex reales: {colors_hex or 'NO DETECTADOS'}\n"
        f"  Fuente: {visual.get('colors_source', 'inferido')}\n"
        f"  Estilo decoración: {visual.get('decoration_style', 'no detectado')}\n"
        f"  Ambiente: {visual.get('atmosphere', 'no detectado')}\n"
        f"  Percepción precio: {visual.get('price_perception', 'no detectado')}\n\n"
        "SERVICIOS REALES:\n"
        f"{services_text or '  (no encontrados)'}\n"
        "RESEÑAS REALES (texto literal para testimonios):\n"
        f"{reviews_text or '  (no encontradas)'}\n"
        f"Rating Google: {reviews.get('rating', 'N/A')}★ "
        f"({reviews.get('total', 0)} reseñas)\n"
        f"Keywords: {', '.join(reviews.get('top_keywords', []))}\n\n"
        "CONTACTO REAL:\n"
        f"  Teléfono: {contact.get('phone', 'no disponible')}\n"
        f"  Dirección: {contact.get('address', 'no disponible')}\n"
        f"  Horarios: {hours_text}\n"
        f"  URL reservas: {contact.get('booking_url') or 'no encontrada'}\n"
        f"  Instagram: {contact.get('instagram_url') or 'no encontrado'} "
        f"({contact.get('instagram_username') or ''})\n"
        f"  Facebook: {contact.get('facebook_url') or 'no encontrado'}\n\n"
        f"PÚBLICO OBJETIVO: {audience.get('description', 'no disponible')}\n"
        f"DIFERENCIADORES: {', '.join(differentiators) or 'no identificados'}\n\n"
        f"DATA QUALITY SCORE: {enriched_data.get('data_quality_score', 0)}/100\n"
        "Genera el prompt completo en DOS PARTES según las instrucciones del sistema."
    )

    return _llm_call(client, system_prompt, user_content, temperature=0.5)


# --------------------------------------------------------------------------
# Main orchestrator (unchanged from v2 except calling updated _generate_web_prompt)
# --------------------------------------------------------------------------

async def enrich_and_generate_prompt(prospect: dict) -> dict:
    """
    Full deep-enrichment pipeline for a single prospect:
      1. Parallel data collection (Google reviews, photos, attributes,
         social profiles, booking platforms, own website)
      2. Visual analysis of Google Maps photos via gpt-4o vision
      3. LLM consolidation of all data into enriched_data JSON
      4. LLM generation of a two-part prompt:
           Part A: Stitch MCP workflow (for Antigravity)
           Part B: Fallback plain-HTML generation

    Returns dict with keys:
      enriched_data, generated_prompt, contact_email,
      data_quality_score, sources_used, photo_urls, visual_analysis
    """

    name = prospect.get("name", "")
    address = prospect.get("address", "")
    gmaps_data = prospect.get("gmaps_data") or {}
    place_id = prospect.get("gmaps_place_id", "")
    website_url = gmaps_data.get("website") or prospect.get("website") or ""
    api_key = settings.google_maps_api_key

    # Extract city from address (rough heuristic)
    city = ""
    if address:
        parts = [p.strip() for p in address.split(",")]
        city = parts[-2] if len(parts) >= 2 else parts[0]

    gh_client = _get_gh_client()

    # ---- Phase 1: Parallel data collection ----
    tasks = [
        get_google_reviews_full(place_id, api_key),   # 0
        get_place_photos_urls(place_id, api_key),      # 1
        get_place_attributes(place_id, api_key),       # 2
        search_social_profiles(name, city),            # 3
        search_booking_platforms(name, city),          # 4
        scrape_own_website(website_url),               # 5
    ]

    results = await asyncio.gather(*tasks, return_exceptions=True)

    reviews: list[dict] = _safe(results[0], [])
    photo_urls: list[str] = _safe(results[1], [])
    attributes: dict = _safe(results[2], {})
    social: dict = _safe(results[3], {})
    booking: dict = _safe(results[4], {})
    own_website: dict = _safe(results[5], {})

    # ---- Phase 2: Visual analysis ----
    visual_analysis: dict = {}
    if photo_urls:
        try:
            image_bytes = await download_images(photo_urls, max_images=6)
            if image_bytes:
                visual_analysis = await analyze_business_images(image_bytes, gh_client)
        except Exception as exc:
            logger.warning("Visual analysis failed: %s", exc)

    # ---- Phase 3: Consolidation via LLM ----
    enriched_data = _consolidate_enriched_data(
        prospect=prospect,
        reviews=reviews,
        attributes=attributes,
        social=social,
        booking=booking,
        own_website=own_website,
        visual_analysis=visual_analysis,
        client=gh_client,
    )

    # ---- Phase 4: Generate two-part web prompt (Stitch MCP + Fallback) ----
    generated_prompt = _generate_web_prompt(enriched_data, gh_client)

    # ---- Build sources_used list ----
    sources_used: list[str] = ["google_maps"]
    if reviews:
        sources_used.append("google_reviews")
    if visual_analysis and visual_analysis.get("colors_real"):
        sources_used.append("vision_ai")
    if social.get("instagram", {}).get("url"):
        sources_used.append("instagram")
    if social.get("facebook", {}).get("url"):
        sources_used.append("facebook")
    for platform in ("treatwell", "booksy", "fresha"):
        if booking.get(platform, {}).get("url"):
            sources_used.append(platform)
    if own_website.get("title"):
        sources_used.append("web_propia")

    # ---- Extract contact email ----
    contact_email = enriched_data.get("contact_real", {}).get("email")
    if contact_email and str(contact_email).lower() in (
        "null", "none", "no encontrado", ""
    ):
        contact_email = None

    data_quality_score = enriched_data.get("data_quality_score", 0)

    return {
        "enriched_data": enriched_data,
        "generated_prompt": generated_prompt,
        "contact_email": contact_email,
        "data_quality_score": data_quality_score,
        "sources_used": sources_used,
        "photo_urls": photo_urls,
        "visual_analysis": visual_analysis,
    }