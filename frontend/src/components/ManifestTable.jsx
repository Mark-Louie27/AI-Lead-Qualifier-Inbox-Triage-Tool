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

const PRIORITY_DOT = { High: "high", Medium: "medium", Low: "low" };

export default function ManifestTable({ results }) {
  return (
    <div className="email-table-wrap">
      <table className="email-table">
        <thead>
          <tr>
            <th>From</th>
            <th>Category</th>
            <th>Priority</th>
            <th>Urgency</th>
            <th>Budget</th>
            <th>What they want</th>
            <th>When</th>
          </tr>
        </thead>
        <tbody>
          {results.map((r) => (
            <tr key={r.id}>
              <td>{r.extraction.sender_name}</td>
              <td>{r.extraction.category}</td>
              <td>
                <span
                  className={`priority-dot ${PRIORITY_DOT[r.extraction.priority]}`}
                />
                {r.extraction.priority}
              </td>
              <td>{r.extraction.urgency_level}</td>
              <td>{r.extraction.budget || "—"}</td>
              <td>{r.extraction.intent}</td>
              <td>{formatTimestamp(r.processed_at)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
