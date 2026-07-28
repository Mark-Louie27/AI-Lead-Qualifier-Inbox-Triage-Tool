"""
Pydantic data models for the AI Inbox Triage & Lead Qualifier.

These models define the exact shape of data that flows out of the LLM
and into the UI. Using Pydantic gives us runtime validation: if the LLM
ever returns something malformed, we fail loudly instead of silently
passing bad data to the dashboard.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class Category(str, Enum):
    URGENT_CLIENT_ISSUE = "Urgent Client Issue"
    POTENTIAL_SALES_LEAD = "Potential Sales Lead"
    GENERAL_INQUIRY = "General Inquiry"
    SPAM_NEWSLETTER = "Spam/Newsletter"


class Priority(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class UrgencyLevel(str, Enum):
    IMMEDIATE = "Immediate"
    WITHIN_24H = "Within 24 Hours"
    THIS_WEEK = "This Week"
    NO_RUSH = "No Rush"


class TriageExtraction(BaseModel):
    """Structured fields extracted directly from the email by the LLM."""

    sender_name: str = Field(description="Best-guess name of the sender.")
    category: Category
    priority: Priority
    intent: str = Field(description="One-sentence summary of what the sender wants.")
    key_action_items: List[str] = Field(
        default_factory=list,
        description="Concrete follow-up actions the VA/client should take.",
    )
    budget: Optional[str] = Field(
        default=None,
        description="Any budget/price figure mentioned, else null.",
    )
    urgency_level: UrgencyLevel
    draft_reply: str = Field(description="Polite, professional draft reply.")


class TriageResult(BaseModel):
    """Full record stored and displayed in the dashboard, one per email."""

    id: str
    raw_email: str
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    extraction: TriageExtraction

    def to_summary_dict(self) -> dict:
        """Flat dict used for the table/dataframe view in Streamlit."""
        e = self.extraction
        return {
            "Sender": e.sender_name,
            "Category": e.category.value,
            "Priority": e.priority.value,
            "Urgency": e.urgency_level.value,
            "Budget": e.budget or "—",
            "Intent": e.intent,
            "Processed At": self.processed_at.strftime("%Y-%m-%d %H:%M"),
        }