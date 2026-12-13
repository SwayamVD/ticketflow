export default function StatCard({ label, value, sub, accent }) {
  return (
    <div className="card p-5 flex flex-col gap-1">
      <span className="section-title">{label}</span>
      <span
        className={`text-3xl font-semibold tracking-tight ${accent ?? "text-text"}`}
      >
        {value ?? "—"}
      </span>
      {sub && <span className="text-xs text-text-faint">{sub}</span>}
    </div>
  );
}
