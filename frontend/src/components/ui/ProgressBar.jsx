/**
 * Thin horizontal progress bar.
 * value: 0–1
 */
export default function ProgressBar({
  value = 0,
  colorClass = "bg-accent",
  className = "",
}) {
  const pct = Math.min(100, Math.max(0, Math.round(value * 100)));
  return (
    <div
      className={`w-full h-1.5 bg-surface-3 rounded-full overflow-hidden ${className}`}
    >
      <div
        className={`h-full rounded-full transition-all duration-500 ${colorClass}`}
        style={{ width: `${pct}%` }}
      />
    </div>
  );
}
