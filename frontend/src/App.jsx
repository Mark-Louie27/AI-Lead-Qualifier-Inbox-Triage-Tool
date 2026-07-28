import { useEffect, useMemo, useState } from "react";
import IntakePanel from "./components/IntakePanel.jsx";
import TicketCard from "./components/TicketCard.jsx";
import ManifestTable from "./components/ManifestTable.jsx";
import ThemeToggle from "./components/ThemeToggle.jsx";
import { triageEmail } from "./api.js";

function getInitialTheme() {
  const saved = localStorage.getItem("inbox-buddy-theme");
  if (saved === "light" || saved === "dark") return saved;
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches
    ? "dark"
    : "light";
}

export default function App() {
  const [theme, setTheme] = useState(getInitialTheme);
  const [rawEmail, setRawEmail] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [view, setView] = useState("tickets");

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
    localStorage.setItem("inbox-buddy-theme", theme);
  }, [theme]);

  const highPriorityCount = useMemo(
    () => results.filter((r) => r.extraction.priority === "High").length,
    [results],
  );

  async function handleAnalyze() {
    setLoading(true);
    setError(null);
    try {
      const result = await triageEmail(rawEmail);
      setResults((prev) => [result, ...prev]);
      setRawEmail("");
    } catch (err) {
      setError(err.message || "Something went wrong reading this email.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div className="brand">
          <div className="logo-dot">📬</div>
          <div>
            <h1>Inbox Buddy</h1>
            <p>Sort your emails in one click</p>
          </div>
        </div>

        <div className="top-bar-right">
          <div className="stat-pills">
            <div className="stat-pill">
              <span className="value">{results.length}</span>
              <span className="label">Sorted</span>
            </div>
            <div className="stat-pill high">
              <span className="value">{highPriorityCount}</span>
              <span className="label">Urgent</span>
            </div>
          </div>
          <ThemeToggle theme={theme} onToggle={setTheme} />
        </div>
      </header>

      <div className="body-grid">
        <IntakePanel
          rawEmail={rawEmail}
          onRawEmailChange={setRawEmail}
          onAnalyze={handleAnalyze}
          loading={loading}
          view={view}
          onViewChange={setView}
        />

        <main className="email-feed">
          {error && <div className="error-banner">{error}</div>}

          {results.length === 0 ? (
            <div className="empty-state">
              <span className="big-emoji">📭</span>
              No emails yet. Paste one on the left and click "Sort This Email".
            </div>
          ) : view === "tickets" ? (
            results.map((r) => <TicketCard key={r.id} result={r} />)
          ) : (
            <ManifestTable results={results} />
          )}
        </main>
      </div>
    </div>
  );
}
