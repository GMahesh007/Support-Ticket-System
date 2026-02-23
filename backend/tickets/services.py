"""
LLM integration service for ticket classification.

Isolates all Anthropic API interaction from the view layer. This enables:
  - Clean unit testing via mocking (no live API calls in tests)
  - Single responsibility: views handle HTTP, services handle business logic
  - Centralized error handling and graceful degradation

On ANY failure — network timeout, malformed JSON, invalid values, missing API key —
the service returns safe fallback values so ticket creation is never blocked.
"""

import json
import logging
from typing import TypedDict

import anthropic
from django.conf import settings

from .models import Ticket

logger = logging.getLogger(__name__)


# ── Type definitions ─────────────────────────────────────────────────────

class ClassificationResult(TypedDict):
    suggested_category: str
    suggested_priority: str


# ── Constants ────────────────────────────────────────────────────────────

VALID_CATEGORIES = {choice[0] for choice in Ticket.Category.choices}
VALID_PRIORITIES = {choice[0] for choice in Ticket.Priority.choices}

FALLBACK_RESULT: ClassificationResult = {
    "suggested_category": Ticket.Category.GENERAL,
    "suggested_priority": Ticket.Priority.MEDIUM,
}

# The system prompt is the core of the LLM integration.
# It constrains output to valid JSON with only allowed values.
SYSTEM_PROMPT = """\
You are a support ticket classifier for a software company. Your job is to \
analyze a customer's ticket description and determine two things:

1. **Category** — exactly one of: billing, technical, account, general
   - billing: payment issues, invoices, charges, subscriptions, refunds, pricing
   - technical: bugs, errors, crashes, performance, integrations, API issues, setup problems
   - account: login issues, password resets, profile changes, permissions, access, account deletion
   - general: anything that doesn't clearly fit the above categories

2. **Priority** — exactly one of: low, medium, high, critical
   - low: general inquiries, feature requests, non-urgent feedback
   - medium: issues affecting workflow but with workarounds available
   - high: significant impact on the user's ability to work, no easy workaround
   - critical: complete service outage, data loss, security vulnerability, payment processing failure

Respond with ONLY a valid JSON object. No explanation, no markdown fencing, no extra text.

Format:
{"category": "<category>", "priority": "<priority>"}"""

MODEL = "claude-3-5-haiku-20241022"
MAX_TOKENS = 64
TIMEOUT_SECONDS = 15.0


# ── Public API ───────────────────────────────────────────────────────────

def classify_ticket(description: str) -> ClassificationResult:
    """
    Call the Anthropic API to classify a ticket description.

    Returns a dict with ``suggested_category`` and ``suggested_priority``.
    On any failure, returns safe fallback values so ticket creation is
    never blocked by an LLM outage.

    Args:
        description: The full ticket description text.

    Returns:
        ClassificationResult with suggested_category and suggested_priority.
    """
    api_key = settings.ANTHROPIC_API_KEY
    if not api_key:
        logger.warning(
            "ANTHROPIC_API_KEY is not configured — returning fallback classification."
        )
        return FALLBACK_RESULT.copy()

    try:
        client = anthropic.Anthropic(api_key=api_key, timeout=TIMEOUT_SECONDS)

        logger.info(
            "Calling Anthropic API for ticket classification (model=%s, desc_length=%d).",
            MODEL,
            len(description),
        )

        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Classify the following support ticket:\n\n"
                        f"{description}"
                    ),
                }
            ],
        )

        raw_text = response.content[0].text.strip()
        logger.debug("LLM raw response: %s", raw_text)

        result = _parse_and_validate(raw_text)
        logger.info(
            "Classification result: category=%s, priority=%s",
            result["suggested_category"],
            result["suggested_priority"],
        )
        return result

    except anthropic.APITimeoutError:
        logger.error("Anthropic API timed out after %.1fs.", TIMEOUT_SECONDS)
        return FALLBACK_RESULT.copy()

    except anthropic.APIError as exc:
        logger.error("Anthropic API error: %s", exc)
        return FALLBACK_RESULT.copy()

    except (json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
        logger.error("Failed to parse LLM response: %s", exc)
        return FALLBACK_RESULT.copy()

    except Exception:
        logger.exception("Unexpected error during ticket classification.")
        return FALLBACK_RESULT.copy()


# ── Internal helpers ─────────────────────────────────────────────────────

def _parse_and_validate(raw_text: str) -> ClassificationResult:
    """
    Parse the LLM JSON response and validate against allowed choices.

    If a field has an invalid value, it falls back to the default rather
    than rejecting the entire response.
    """
    data = json.loads(raw_text)

    category = str(data.get("category", "")).lower().strip()
    priority = str(data.get("priority", "")).lower().strip()

    if category not in VALID_CATEGORIES:
        logger.warning(
            "LLM returned invalid category '%s' — falling back to 'general'.",
            category,
        )
        category = Ticket.Category.GENERAL

    if priority not in VALID_PRIORITIES:
        logger.warning(
            "LLM returned invalid priority '%s' — falling back to 'medium'.",
            priority,
        )
        priority = Ticket.Priority.MEDIUM

    return {
        "suggested_category": category,
        "suggested_priority": priority,
    }
