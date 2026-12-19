import logging
from typing import Sequence

from openai import OpenAI, OpenAIError

from backend.app import config


LOGGER = logging.getLogger(__name__)


class GrokUnavailable(RuntimeError):
    """Raised when a safe Grok response cannot be generated."""


def generate_response(messages: Sequence[dict[str, str]]) -> str:
    if not config.XAI_API_KEY:
        raise GrokUnavailable(
            "XAI_API_KEY is not configured; using the clearly labeled demo response."
        )

    try:
        client = OpenAI(
            api_key=config.XAI_API_KEY,
            base_url=config.XAI_BASE_URL,
            timeout=config.GROK_TIMEOUT_SECONDS,
            max_retries=1,
        )
        response = client.responses.create(
            model=config.GROK_MODEL,
            input=list(messages),
            max_output_tokens=600,
            store=False,
        )
    except OpenAIError as exc:
        LOGGER.warning("Grok request failed (%s).", type(exc).__name__)
        raise GrokUnavailable(
            "Grok could not respond. Check the xAI API configuration and try again."
        ) from exc

    text = response.output_text.strip()
    if not text:
        raise GrokUnavailable("Grok returned an empty response; using the demo fallback.")
    return text
