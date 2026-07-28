export default function ThemeToggle({ theme, onToggle }) {
  return (
    <div className="theme-toggle">
      <button
        type="button"
        className={theme === "light" ? "active" : ""}
        onClick={() => onToggle("light")}
        aria-label="Light mode"
        title="Light mode"
      >
        ☀️
      </button>
      <button
        type="button"
        className={theme === "dark" ? "active" : ""}
        onClick={() => onToggle("dark")}
        aria-label="Dark mode"
        title="Dark mode"
      >
        🌙
      </button>
    </div>
  );
}
