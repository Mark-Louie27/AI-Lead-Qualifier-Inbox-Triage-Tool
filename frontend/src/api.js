const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/**
 * Sends raw email text to the FastAPI backend for triage.
 * Throws an Error with a readable message on failure.
 */
export async function triageEmail(rawEmail) {
  const res = await fetch(`${API_BASE}/triage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ raw_email: rawEmail }),
  });

  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      detail = body.detail || detail;
    } catch {
      // response wasn't JSON, keep the generic message
    }
    throw new Error(detail);
  }

  return res.json();
}

/** Fetches everything the backend has triaged this session. */
export async function fetchHistory() {
  const res = await fetch(`${API_BASE}/triage/history`);
  if (!res.ok) {
    throw new Error(`Failed to load history (${res.status})`);
  }
  return res.json();
}
