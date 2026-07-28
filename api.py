"""
Optional FastAPI backend — exposes the same triage engine over HTTP.

Use this if you want to feed emails in programmatically (e.g. from a
Gmail push notification, Zapier/Make webhook, or a helpdesk integration)
instead of pasting them into the Streamlit UI.

Run with:  uvicorn api:app --reload --port 8000
Docs at:   http://localhost:8000/docs
"""

from __future__ import annotations

from typing import List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.models import TriageResult
from backend.triage_engine import TriageProcessingError, process_email

load_dotenv()

app = FastAPI(
    title="AI Inbox Triage & Lead Qualifier API",
    description="Categorize, extract, and draft replies for inbound client emails.",
    version="1.0.0",
)

# Allow the local Vite dev server (and any deployed frontend origin you add)
# to call this API from the browser.
FRONTEND_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    # Add your deployed frontend URL here once you deploy, e.g.:
    # "https://your-app.onrender.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory store for this prototype. Swap for a real DB (Postgres/SQLite)
# before using this in production.
_HISTORY: List[TriageResult] = []


class EmailPayload(BaseModel):
    raw_email: str


class WebhookPayload(BaseModel):
    """
    Generic webhook shape. Most email-forwarding services (Zapier, Make,
    SendGrid inbound parse, etc.) will map onto something like this —
    adjust field names to match your actual provider's payload.
    """

    from_name: str | None = None
    from_address: str | None = None
    subject: str | None = None
    body: str


@app.post("/triage", response_model=TriageResult)
def triage_email(payload: EmailPayload) -> TriageResult:
    """Triage a single raw email and return the structured result."""
    try:
        result = process_email(payload.raw_email)
    except TriageProcessingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    _HISTORY.insert(0, result)
    return result


@app.post("/webhook/email", response_model=TriageResult)
def webhook_email(payload: WebhookPayload) -> TriageResult:
    """
    Ingestion endpoint for external email-forwarding webhooks. Reassembles
    a raw-email-style string from the structured payload, then triages it.
    """
    reconstructed = (
        f"From: {payload.from_name or ''} <{payload.from_address or ''}>\n"
        f"Subject: {payload.subject or ''}\n\n"
        f"{payload.body}"
    )
    try:
        result = process_email(reconstructed)
    except TriageProcessingError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    _HISTORY.insert(0, result)
    return result


@app.get("/triage/history", response_model=List[TriageResult])
def get_history() -> List[TriageResult]:
    """Return all triaged emails processed by this server instance."""
    return _HISTORY


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
