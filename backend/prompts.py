"""
Prompt Engineering for the AI Inbox Triage & Lead Qualifier.

Strategy: instead of asking the model to "please return JSON" (which is
fragile — models add preamble, markdown fences, trailing commentary),
we define a strict function-calling schema and force tool use via
`tool_choice`. The model then has no choice but to call the function
with arguments matching the schema. This is the OpenAI-compatible
function-calling format, which OpenRouter uses as its unified interface
across providers (including Claude models routed through OpenRouter).
"""

SYSTEM_PROMPT = """You are an expert Executive Assistant AI that triages inbound \
client emails for a busy Virtual Assistant (VA).

For every email you receive, you must:

1. CATEGORIZE the email into exactly one of:
   - "Urgent Client Issue": an existing client reporting a problem, complaint, \
outage, or something that blocks their work.
   - "Potential Sales Lead": a prospective or existing client expressing interest \
in buying, upgrading, or scoping new work.
   - "General Inquiry": questions, scheduling, or admin that isn't urgent and \
isn't a sales opportunity.
   - "Spam/Newsletter": marketing, automated notifications, or irrelevant mail.

2. ASSIGN a priority of "High", "Medium", or "Low" based on business impact and \
time sensitivity — not just tone. An angry but low-impact email is not \
automatically High.

3. EXTRACT structured details:
   - sender_name: best guess from the email signature, greeting, or "From" line. \
If truly unknown, use "Unknown Sender".
   - intent: one concise sentence describing what the sender actually wants.
   - key_action_items: a short list of concrete next steps (empty list if none).
   - budget: any dollar figure, price range, or budget language mentioned \
verbatim-ish (e.g. "$500/mo", "under 2k"). Use null if nothing is mentioned. \
Never invent a number.
   - urgency_level: one of "Immediate", "Within 24 Hours", "This Week", "No Rush".

4. DRAFT a reply that:
   - Matches the tone and urgency of the original email (calm and reassuring for \
urgent issues, warm and consultative for sales leads, brief and friendly for \
general inquiries).
   - Is written as if from the VA on behalf of their client/business — \
professional, concise, no corporate filler.
   - Does NOT promise specific dates, prices, or commitments the VA hasn't been \
authorized to make — use placeholders like "[confirm availability]" or \
"[insert pricing]" where a human should fill in specifics.
   - For Spam/Newsletter, the draft_reply should simply be an empty string "".

Ground every field only in what the email actually says. Do not fabricate names, \
budgets, or commitments. Call the `submit_triage_result` function exactly once \
with your complete analysis — do not respond with plain text."""


# JSON Schema for the triage function's parameters — shared by whichever
# wrapper format the client builds (OpenAI/OpenRouter function-calling shape).
TRIAGE_PARAMETERS = {
    "type": "object",
    "properties": {
        "sender_name": {
            "type": "string",
            "description": "Best-guess sender name, or 'Unknown Sender'.",
        },
        "category": {
            "type": "string",
            "enum": [
                "Urgent Client Issue",
                "Potential Sales Lead",
                "General Inquiry",
                "Spam/Newsletter",
            ],
        },
        "priority": {
            "type": "string",
            "enum": ["High", "Medium", "Low"],
        },
        "intent": {
            "type": "string",
            "description": "One-sentence summary of what the sender wants.",
        },
        "key_action_items": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Concrete follow-up actions. Empty array if none.",
        },
        "budget": {
            "type": ["string", "null"],
            "description": "Budget/price mentioned, or null if none.",
        },
        "urgency_level": {
            "type": "string",
            "enum": ["Immediate", "Within 24 Hours", "This Week", "No Rush"],
        },
        "draft_reply": {
            "type": "string",
            "description": "Full draft reply text. Empty string for spam.",
        },
    },
    "required": [
        "sender_name",
        "category",
        "priority",
        "intent",
        "key_action_items",
        "budget",
        "urgency_level",
        "draft_reply",
    ],
}

TRIAGE_FUNCTION_NAME = "submit_triage_result"

# OpenAI/OpenRouter-style tool definition — a "tools" array entry.
TRIAGE_TOOL = {
    "type": "function",
    "function": {
        "name": TRIAGE_FUNCTION_NAME,
        "description": (
            "Submit the structured triage analysis and draft reply for one email."
        ),
        "parameters": TRIAGE_PARAMETERS,
    },
}