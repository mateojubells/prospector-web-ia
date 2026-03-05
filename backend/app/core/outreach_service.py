"""
Outreach service — generates a personalised cold email via LLM and sends it
through the Resend API.
"""

from __future__ import annotations

import json
import logging
import re

import resend
from azure.ai.inference import ChatCompletionsClient
from azure.ai.inference.models import SystemMessage, UserMessage
from azure.core.credentials import AzureKeyCredential

from app.config import settings

logger = logging.getLogger(__name__)

_GITHUB_MODELS_ENDPOINT = "https://models.inference.ai.azure.com"


def _get_gh_client() -> ChatCompletionsClient:
    return ChatCompletionsClient(
        endpoint=_GITHUB_MODELS_ENDPOINT,
        credential=AzureKeyCredential(settings.github_token),
    )


# --------------------------------------------------------------------------
# Step 1 — generate email copy via LLM
# --------------------------------------------------------------------------

def _generate_email_copy(prospect: dict, client: ChatCompletionsClient) -> dict:
    """
    Ask the LLM to write a short, conversational cold email including
    the demo URL. Returns {"subject": str, "body_html": str, "body_text": str}.
    """

    enriched = prospect.get("enriched_data") or {}
    demo_url = prospect.get("demo_url", "")

    system_prompt = (
        "Eres un copywriter especializado en emails de ventas B2B para agencias de diseño web. "
        "Escribes emails cortos (máximo 150 palabras), conversacionales, sin jerga corporativa, "
        "y con una propuesta de valor clara.\n\n"
        "Debes responder ÚNICAMENTE con un JSON válido (sin bloques de código markdown) con esta estructura:\n"
        "{\n"
        '  "subject": "Asunto del email",\n'
        '  "body_html": "<p>Contenido HTML del email</p>",\n'
        '  "body_text": "Contenido en texto plano del email"\n'
        "}\n"
        "El email DEBE:\n"
        "- Mencionar el nombre del negocio\n"
        "- Explicar que se ha creado una demo personalizada de su futura web\n"
        "- Incluir el enlace a la demo\n"
        "- Ser amigable y directo\n"
        "- Terminar con una llamada a la acción clara\n"
        "Responde SOLO con el JSON."
    )

    user_content = (
        f"Nombre del negocio: {prospect.get('name', 'el negocio')}\n"
        f"Ciudad: {prospect.get('address', 'su ciudad')}\n"
        f"Resumen del negocio: {enriched.get('business_summary', 'Negocio local')}\n"
        f"Servicios clave: {', '.join(enriched.get('key_services', []))}\n"
        f"URL de la demo: {demo_url}\n"
    )

    response = client.complete(
        model=settings.github_model,
        messages=[
            SystemMessage(content=system_prompt),
            UserMessage(content=user_content),
        ],
        temperature=0.6,
    )

    raw = response.choices[0].message.content.strip()
    # Strip potential ```json fences
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.error("LLM email copy response was not valid JSON: %s", raw[:500])
        raise RuntimeError(f"LLM failed to produce valid email JSON: {exc}") from exc

    # Validate required keys
    for key in ("subject", "body_html", "body_text"):
        if key not in parsed:
            raise RuntimeError(f"LLM email JSON missing required key: {key}")

    return parsed


# --------------------------------------------------------------------------
# Step 2 — send via Resend
# --------------------------------------------------------------------------

def _send_email(to_email: str, email_copy: dict) -> str:
    """Send the email through Resend and return the Resend email ID."""
    resend.api_key = settings.resend_api_key

    params: resend.Emails.SendParams = {
        "from": settings.from_email,
        "to": [to_email],
        "subject": email_copy["subject"],
        "html": email_copy["body_html"],
        "text": email_copy["body_text"],
    }

    result = resend.Emails.send(params)
    email_id: str = result.get("id", "unknown") if isinstance(result, dict) else getattr(result, "id", "unknown")
    logger.info("Email sent via Resend to %s — id=%s", to_email, email_id)
    return email_id


# --------------------------------------------------------------------------
# Main orchestrator
# --------------------------------------------------------------------------

async def generate_and_send_email(prospect: dict) -> str:
    """
    Full outreach pipeline for a single prospect:
    1. Generate email copy via LLM
    2. Send via Resend
    Returns the Resend email ID.
    """
    gh_client = _get_gh_client()

    # 1 — Generate copy
    email_copy = _generate_email_copy(prospect, gh_client)

    # 2 — Send
    contact_email = prospect.get("contact_email", "")
    if not contact_email:
        raise ValueError("Prospect has no contact_email — cannot send outreach email")

    email_id = _send_email(contact_email, email_copy)
    return email_id
