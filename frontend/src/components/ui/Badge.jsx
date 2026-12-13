/**
 * Generic badge — pass bg/text/border as Tailwind classes via `colors`,
 * or use the preset `variant` prop.
 */
export default function Badge({ children, colors, className = "" }) {
  const c = colors ?? {
    bg: "bg-surface-3",
    text: "text-text-muted",
    border: "border-border",
  };
  return (
    <span
      className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md border text-xs font-medium
        ${c.bg} ${c.text} ${c.border} ${className}`}
    >
      {children}
    </span>
  );
}
