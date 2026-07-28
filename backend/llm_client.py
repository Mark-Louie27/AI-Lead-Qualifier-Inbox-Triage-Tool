"""
Thin wrapper around OpenRouter's chat completions API.

OpenRouter exposes an OpenAI-compatible endpoint, so we use the `openai`
Python SDK pointed at OpenRouter's base URL. This lets you route to Claude
(via the "anthropic/claude-..." model slug) or swap to any other model
OpenRouter supports by changing one env var — no other code changes needed.

Responsible only for: sending the email + system prompt, forcing the
`submit_triage_result` function call, and returning the parsed arguments
dict. Validation into a Pydantic model happens one layer up in
triage_engine.py.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from openai import OpenAI

from .prompts import SYSTEM_PROMPT, TRIAGE_FUNCTION_NAME, TRIAGE_TOOL

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# Any OpenRouter model slug works here — see https://openrouter.ai/models.
# Defaults to Claude Sonnet routed through OpenRouter; override via env var
# if you want a different model without touching code.
DEFAULT_MODEL = "anthropic/claude-sonnet-4.5"
MAX_TOKENS = 1500


class TriageLLMError(RuntimeError):
    """Raised when the LLM fails to return a valid tool call."""


def _get_client() -> OpenAI:
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if not api_key:
        raise TriageLLMError(
            "OPENROUTER_API_KEY is not set. Add it to your .env file or "
            "environment variables. Get one at https://openrouter.ai/keys"
        )
    return OpenAI(base_url=OPENROUTER_BASE_URL, api_key=api_key)


def extract_triage_data(raw_email_text: str) -> Dict[str, Any]:
    """
    Send the raw email to the configured model via OpenRouter and return
    the structured triage dict exactly as produced by the
    `submit_triage_result` function call.

    Raises TriageLLMError if the model does not return a usable tool call.
    """
    client = _get_client()
    model = os.environ.get("OPENROUTER_MODEL", DEFAULT_MODEL)

    response = client.chat.completions.create(
        model=model,
        max_tokens=MAX_TOKENS,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Here is the raw email to triage:\n\n{raw_email_text}",
            },
        ],
        tools=[TRIAGE_TOOL],
        tool_choice={
            "type": "function",
            "function": {"name": TRIAGE_FUNCTION_NAME},
        },
        # Identifies this app on OpenRouter's dashboard/rankings — optional
        # but harmless to include.
        extra_headers={
            "X-Title": "AI Inbox Triage & Lead Qualifier",
        },
    )

    message = response.choices[0].message
    tool_calls = message.tool_calls or []

    for call in tool_calls:
        if call.function.name == TRIAGE_FUNCTION_NAME:
            try:
                return json.loads(call.function.arguments)
            except json.JSONDecodeError as exc:
                raise TriageLLMError(
                    f"Model returned malformed JSON arguments: {exc}\n"
                    f"Raw arguments: {call.function.arguments}"
                ) from exc

    raise TriageLLMError(
        "Model did not return a submit_triage_result function call. "
        f"Raw response: {message}"
    )