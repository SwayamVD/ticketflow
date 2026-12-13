/**
 * Format an ISO datetime string to a human-readable relative time.
 */
export function timeAgo(isoString) {
  if (!isoString) return "—";
  const now = Date.now();
  const then = new Date(isoString).getTime();
  const diffSecs = Math.floor((now - then) / 1000);

  if (diffSecs < 60) return "just now";
  if (diffSecs < 3600) return `${Math.floor(diffSecs / 60)}m ago`;
  if (diffSecs < 86400) return `${Math.floor(diffSecs / 3600)}h ago`;
  if (diffSecs < 2592000) return `${Math.floor(diffSecs / 86400)}d ago`;
  return new Date(isoString).toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

/**
 * Format an ISO datetime string to a readable date/time.
 */
export function formatDate(isoString) {
  if (!isoString) return "—";
  return new Date(isoString).toLocaleString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/**
 * Format a 0–1 confidence number as a percentage string.
 */
export function pct(value) {
  if (value == null) return "—";
  return `${Math.round(value * 100)}%`;
}

/**
 * Capitalise the first letter of a string.
 */
export function cap(str) {
  if (!str) return "—";
  return str.charAt(0).toUpperCase() + str.slice(1);
}

/**
 * Map a priority string to Tailwind colour classes.
 */
export const priorityColor = {
  Critical: { bg: "bg-critical-subtle", text: "text-critical", border: "border-critical/30" },
  High:     { bg: "bg-high-subtle",     text: "text-high",     border: "border-high/30" },
  Medium:   { bg: "bg-medium-subtle",   text: "text-medium",   border: "border-medium/30" },
  Low:      { bg: "bg-low-subtle",      text: "text-low",      border: "border-low/30" },
};

/**
 * Map a status string to Tailwind colour classes.
 */
export const statusColor = {
  open:        { bg: "bg-info-subtle",    text: "text-info",    border: "border-info/30" },
  in_progress: { bg: "bg-warning-subtle", text: "text-warning", border: "border-warning/30" },
  resolved:    { bg: "bg-success-subtle", text: "text-success", border: "border-success/30" },
  closed:      { bg: "bg-surface-3",      text: "text-text-faint", border: "border-border" },
};

export function statusLabel(s) {
  return { open: "Open", in_progress: "In Progress", resolved: "Resolved", closed: "Closed" }[s] ?? cap(s);
}
