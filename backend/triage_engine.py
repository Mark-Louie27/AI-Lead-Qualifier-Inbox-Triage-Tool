"""
Core orchestration layer: raw email text in -> validated TriageResult out.

This is the single function both the Streamlit UI and the FastAPI backend
call, so the triage logic lives in exactly one place.
"""

from __future__ import annotations

import uuid

from pydantic import ValidationError

from .llm_client import TriageLLMError, extract_triage_data
from .models import TriageExtraction, TriageResult


class TriageProcessingError(RuntimeError):
    """Raised when an email cannot be turned into a valid TriageResult."""


def process_email(raw_email_text: str) -> TriageResult:
    """
    Run one email through the LLM and return a validated TriageResult.

    Raises TriageProcessingError on empty input, LLM failure, or a
    response that doesn't match the expected schema.
    """
    if not raw_email_text or not raw_email_text.strip():
        raise TriageProcessingError("Email text is empty — nothing to triage.")

    try:
        raw_data = extract_triage_data(raw_email_text)
    except TriageLLMError as exc:
        raise TriageProcessingError(f"LLM call failed: {exc}") from exc

    try:
        extraction = TriageExtraction.model_validate(raw_data)
    except ValidationError as exc:
        raise TriageProcessingError(
            f"LLM returned data that failed schema validation: {exc}"
        ) from exc

    return TriageResult(
        id=str(uuid.uuid4()),
        raw_email=raw_email_text,
        extraction=extraction,
    )
