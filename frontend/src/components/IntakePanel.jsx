export default function IntakePanel({
  rawEmail,
  onRawEmailChange,
  onAnalyze,
  loading,
  view,
  onViewChange,
}) {
  return (
    <aside className="intake-panel">
      <div>
        <h2>📥 Paste an Email</h2>
        <p className="hint">
          Copy the full email — including who it's from — and paste it below.
        </p>
        <textarea
          value={rawEmail}
          onChange={(e) => onRawEmailChange(e.target.value)}
          placeholder={
            "From: jane@clientco.com\nSubject: Need this fixed ASAP\n\n" +
            "Hi, our checkout page has been down since this morning and " +
            "we're losing sales. Can someone look at this today?\n\nThanks,\nJane"
          }
        />
      </div>

      <button
        className="btn-primary"
        onClick={onAnalyze}
        disabled={loading || !rawEmail.trim()}
        type="button"
      >
        {loading ? "Reading it now…" : "✨ Sort This Email"}
      </button>

      <div>
        <h2 style={{ fontSize: 14, marginBottom: 8 }}>
          How to see your emails
        </h2>
        <div className="view-toggle">
          <button
            className={view === "tickets" ? "active" : ""}
            onClick={() => onViewChange("tickets")}
            type="button"
          >
            🗂️ Cards
          </button>
          <button
            className={view === "manifest" ? "active" : ""}
            onClick={() => onViewChange("manifest")}
            type="button"
          >
            📋 List
          </button>
        </div>
      </div>
    </aside>
  );
}
