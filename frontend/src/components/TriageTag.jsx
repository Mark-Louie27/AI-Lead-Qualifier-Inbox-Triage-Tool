const CATEGORY_INFO = {
  "Urgent Client Issue": {
    emoji: "🚨",
    label: "Urgent Issue",
    cls: "category-urgent",
  },
  "Potential Sales Lead": {
    emoji: "💰",
    label: "Sales Lead",
    cls: "category-lead",
  },
  "General Inquiry": { emoji: "💬", label: "General", cls: "category-general" },
  "Spam/Newsletter": { emoji: "🗑️", label: "Spam", cls: "category-spam" },
};

const PRIORITY_INFO = {
  High: { emoji: "🔴", cls: "priority-high" },
  Medium: { emoji: "🟡", cls: "priority-medium" },
  Low: { emoji: "🟢", cls: "priority-low" },
};

/** Friendly colorful badges for category + priority — no jargon, just color and emoji. */
export default function TriageTag({ category, priority }) {
  const cat = CATEGORY_INFO[category] || {
    emoji: "📧",
    label: category,
    cls: "category-general",
  };
  const pri = PRIORITY_INFO[priority] || PRIORITY_INFO.Medium;

  return (
    <div className="badge-row">
      <span className={`badge ${cat.cls}`}>
        {cat.emoji} {cat.label}
      </span>
      <span className={`badge ${pri.cls}`}>
        {pri.emoji} {priority} Priority
      </span>
    </div>
  );
}
