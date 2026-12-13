import ProgressBar from "../ui/ProgressBar";

const CATEGORY_COLORS = {
  Network: "bg-blue-400",
  Software: "bg-purple-400",
  Hardware: "bg-orange-400",
  Access: "bg-yellow-400",
  Billing: "bg-green-400",
  Email: "bg-pink-400",
  Security: "bg-red-400",
  ServiceRequest: "bg-cyan-400",
  Database: "bg-indigo-400",
  Auth: "bg-violet-400",
};

const PRIORITY_COLORS = {
  Critical: "bg-critical",
  High: "bg-high",
  Medium: "bg-medium",
  Low: "bg-low",
};

function BarChart({ data, colorMap, defaultColor = "bg-accent" }) {
  const entries = Object.entries(data).sort((a, b) => b[1] - a[1]);
  const max = Math.max(...entries.map(([, v]) => v), 1);

  return (
    <div className="flex flex-col gap-2.5">
      {entries.map(([label, count]) => (
        <div key={label} className="flex items-center gap-3">
          <span className="text-xs text-text-muted w-28 flex-shrink-0 truncate">
            {label}
          </span>
          <ProgressBar
            value={count / max}
            colorClass={colorMap[label] ?? defaultColor}
            className="flex-1"
          />
          <span className="text-xs text-text-faint w-6 text-right tabular-nums">
            {count}
          </span>
        </div>
      ))}
    </div>
  );
}

export default function DistributionChart({ analytics }) {
  if (!analytics) return null;
  const { by_category, by_priority } = analytics;

  return (
    <div className="grid md:grid-cols-2 gap-4">
      <div className="card p-5">
        <p className="section-title mb-4">By Category</p>
        {by_category && Object.keys(by_category).length > 0 ? (
          <BarChart data={by_category} colorMap={CATEGORY_COLORS} />
        ) : (
          <p className="text-xs text-text-faint">No data</p>
        )}
      </div>

      <div className="card p-5">
        <p className="section-title mb-4">By Priority</p>
        {by_priority && Object.keys(by_priority).length > 0 ? (
          <BarChart data={by_priority} colorMap={PRIORITY_COLORS} />
        ) : (
          <p className="text-xs text-text-faint">No data</p>
        )}
      </div>
    </div>
  );
}
