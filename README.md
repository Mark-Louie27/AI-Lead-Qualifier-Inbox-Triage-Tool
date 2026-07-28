# AI Inbox Triage & Lead Qualifier

An AI-powered dispatch board for Virtual Assistants: paste a client email, and
get an instant category, priority score, structured extraction (sender, intent,
action items, budget, urgency), and a ready-to-send draft reply — powered by
Claude's tool-use API for guaranteed structured JSON output.

![Inbox Buddy dashboard — dark mode](docs/dashboard.png)

There are **two ways to run the UI** — pick one:

- **`streamlit_app.py`** — single-command Python dashboard, fastest to run locally, no Node required.
- **`frontend/`** — "Inbox Buddy," a custom-designed, non-technical-friendly React app with bright colors and a light/dark mode toggle, talking to the FastAPI backend (`api.py`) over HTTP. Use this if you want your own branding/UI or a frontend deployed separately from the AI logic.

Both call the exact same triage logic in `backend/`, so results are identical either way.

## Features

- **Categorization**: Urgent Client Issue / Potential Sales Lead / General Inquiry / Spam
- **Priority scoring**: High / Medium / Low
- **Structured extraction**: sender name, intent, action items, budget, urgency level
- **Auto-drafted replies**, tone-matched to the email
- **Two frontends**: a Streamlit dashboard, or a custom React app
- **FastAPI backend** for the React app and for webhook-based ingestion (Zapier, Make, inbound email parsers)

## 1. Backend setup (required either way)

```bash
# Clone / unzip the project, then:
cd ai-inbox-triage
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# then edit .env and paste in your OpenRouter API key
# (get one at https://openrouter.ai/keys)
```

This app calls Claude (or any model you choose) **through OpenRouter**
rather than the Anthropic API directly — set `OPENROUTER_MODEL` in `.env`
to any [OpenRouter model slug](https://openrouter.ai/models) to switch
models without touching code.

## 2a. Option A — Run the Streamlit dashboard (simplest)

```bash
streamlit run streamlit_app.py
```

Opens at `http://localhost:8501`. Self-contained — no separate backend process needed, and no Node/npm required.

## 2b. Option B — Run the React frontend + FastAPI backend

**Terminal 1 — start the API:**

```bash
uvicorn api:app --reload --port 8000
```

Interactive API docs at `http://localhost:8000/docs`.

**Terminal 2 — start the frontend:**

```bash
cd frontend
npm install
cp .env.example .env   # optional, defaults to http://localhost:8000
npm run dev
```

Opens at `http://localhost:5173`. The frontend calls `POST /triage` on the API
for every "Analyze Email" click. CORS is already configured in `api.py` to
allow `localhost:5173` — if you deploy the frontend elsewhere, add its origin
to the `FRONTEND_ORIGINS` list in `api.py`.

### About the React frontend's design ("Inbox Buddy")

Designed for non-technical users: bright colors, plain-language labels (no
jargon like "manifest" or "ticket"), colorful emoji badges for category and
priority, and a light/dark mode toggle (top-right, persists via
`localStorage`). Type pairing is Poppins (headings) + Nunito Sans (body) —
all styling lives in `frontend/src/index.css` as CSS variables if you want to
re-theme it.

## 3. FastAPI backend endpoints

- `POST /triage` — `{"raw_email": "..."}` → full `TriageResult` JSON
- `POST /webhook/email` — `{"from_name", "from_address", "subject", "body"}` →
  triages a reconstructed email (adjust field names to match your webhook provider)
- `GET /triage/history` — everything processed by this server instance
- `GET /health` — health check

## How structured output is guaranteed

Rather than prompting the model to "return JSON" (fragile — models can add
preamble or markdown fences), `backend/prompts.py` defines a strict
OpenAI-compatible **function schema** (`submit_triage_result`), and
`backend/llm_client.py` forces its use via
`tool_choice={"type": "function", "function": {"name": "submit_triage_result"}}`
when calling OpenRouter. The model has no path to respond except by calling
that function with schema-valid arguments, which `backend/models.py` then
validates again with Pydantic before it ever reaches the UI.

**Why OpenRouter:** it exposes an OpenAI-compatible endpoint in front of many
providers, so `backend/llm_client.py` uses the standard `openai` Python SDK
pointed at `https://openrouter.ai/api/v1`. Set `OPENROUTER_MODEL` to route to
Claude (default: `anthropic/claude-sonnet-4.5`), GPT, or any other model
OpenRouter supports with tool calling — no code changes required.

## Deployment

**Streamlit Community Cloud** (dashboard only):

1. Push this repo to GitHub.
2. On [share.streamlit.io](https://share.streamlit.io), point to `streamlit_app.py`.
3. In the app's "Secrets" settings, add:

```
   OPENROUTER_API_KEY = "sk-or-v1-..."
```

**Render** (dashboard, or API, or both as separate services):

1. New Web Service → connect the repo.
2. Build command: `pip install -r requirements.txt`
3. Start command:
   - Dashboard: `streamlit run streamlit_app.py --server.port $PORT --server.address 0.0.0.0`
   - API: `uvicorn api:app --host 0.0.0.0 --port $PORT`
4. Add `OPENROUTER_API_KEY` as an environment variable in Render's dashboard.

**Deploying the React frontend** (Render Static Site, Vercel, or Netlify all work):

1. Build command: `npm install && npm run build` (in the `frontend/` directory)
2. Publish directory: `frontend/dist`
3. Set the `VITE_API_BASE_URL` env var to your deployed API's URL (e.g. `https://your-api.onrender.com`)
4. Add that same frontend URL to `FRONTEND_ORIGINS` in `api.py` and redeploy the API, or the browser will get blocked by CORS.

## Extending this prototype

- **Persistence**: swap the in-memory `_HISTORY` list in `api.py` and Streamlit's
  `session_state` for SQLite/Postgres so data survives restarts.
- **Real inbox connection**: add a Gmail/Outlook OAuth poller that calls
  `backend.triage_engine.process_email()` for each new message and posts
  results to `/webhook/email` or a Slack channel.
- **Send replies directly**: wire the `draft_reply` field into an SMTP/Gmail
  API "send" action once a VA approves it in the UI.
- **Multi-tenant**: add a client/account ID to `TriageResult` if one VA
  manages several inboxes.

## Project structure

```
ai-inbox-triage/
├── backend/
│   ├── models.py           # Pydantic schemas (Category, Priority, TriageResult, ...)
│   ├── prompts.py          # System prompt + OpenAI-style function schema
│   ├── llm_client.py       # OpenRouter API call (OpenAI-compatible), forces tool use
│   └── triage_engine.py    # raw email -> validated TriageResult
├── streamlit_app.py         # Option A: self-contained Python dashboard
├── api.py                   # FastAPI backend (required for Option B, also serves webhooks)
├── frontend/                 # Option B: "Inbox Buddy" — bright, non-technical React UI
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js            # fetch wrapper calling the FastAPI backend
│   │   ├── index.css         # design tokens + all styling (light/dark theme)
│   │   └── components/
│   │       ├── IntakePanel.jsx
│   │       ├── TicketCard.jsx
│   │       ├── TriageTag.jsx     # category/priority emoji badges
│   │       ├── ManifestTable.jsx
│   │       ├── CopyButton.jsx
│   │       └── ThemeToggle.jsx   # light/dark mode switch
│   ├── package.json
│   └── vite.config.js
├── docs/
│   └── screenshot-dashboard.png
├── requirements.txt
└── .env.example
```
