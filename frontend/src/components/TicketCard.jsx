import { useState } from "react";
import TriageTag from "./TriageTag.jsx";
import CopyButton from "./CopyButton.jsx";

function formatTimestamp(iso) {
  try {
    return new Date(iso).toLocaleString(undefined, {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch {
    return iso;
  }
}

export default function TicketCard({ result }) {
  const [tab, setTab] = useState("reply");
  const e = result.extraction;

  return (
    <article className="email-card">
      <div className="email-card-header">
        <div>
          <p className="sender">{e.sender_name}</p>
          <span className="timestamp">
            {formatTimestamp(result.processed_at)}
          </span>
        </div>
        <TriageTag category={e.category} priority={e.priority} />
      </div>

      <p className="email-intent">{e.intent}</p>

      <div className="email-meta-row">
        <div className="meta-chip">
          <span className="label">How urgent</span>
          <span className="value">{e.urgency_level}</span>
        </div>
        <div className="meta-chip">
          <span className="label">Budget mentioned</span>
          <span className="value">{e.budget || "Not mentioned"}</span>
        </div>
      </div>

      {e.key_action_items?.length > 0 && (
        <ul className="action-items">
          {e.key_action_items.map((item, i) => (
            <li key={i}>{item}</li>
          ))}
        </ul>
      )}

      <div className="card-tabs">
        <div className="tab-buttons">
          <button
            className={tab === "reply" ? "active" : ""}
            onClick={() => setTab("reply")}
            type="button"
          >
            ✉️ Suggested Reply
          </button>
          <button
            className={tab === "json" ? "active" : ""}
            onClick={() => setTab("json")}
            type="button"
          >
            🧾 Details
          </button>
        </div>

        {tab === "reply" && (
          <div className="tab-panel">
            {e.draft_reply ? (
              <>
                <CopyButton text={e.draft_reply} />
                <pre>{e.draft_reply}</pre>
              </>
            ) : (
              <pre style={{ color: "var(--text-muted)" }}>
                No reply needed — looks like spam or a newsletter.
              </pre>
            )}
          </div>
        )}

        {tab === "json" && (
          <div className="tab-panel data">
            <CopyButton text={JSON.stringify(result, null, 2)} />
            <pre>{JSON.stringify(result, null, 2)}</pre>
          </div>
        )}
      </div>

      <details className="raw-email-toggle">
        <summary>Show original email</summary>
        <pre>{result.raw_email}</pre>
      </details>
    </article>
  );
}
