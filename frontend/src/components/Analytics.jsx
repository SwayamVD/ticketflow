import React, { useEffect, useState } from "react";
import { ticketsAPI } from "../services/api.js";
import { IconBarChart } from "../utils/icons.jsx";

const StatCard = ({ label, value, color }) => (
  <div className="card-dark p-5">
    <p className="text-sm text-dark-text-muted mb-2">{label}</p>
    <p className={`text-3xl font-bold ${color ?? "text-dark-text"}`}>
      {value ?? 0}
    </p>
  </div>
);

const BarRow = ({ label, value, max, color }) => (
  <div className="flex items-center gap-3">
    <span className="text-sm text-dark-text-muted w-20 shrink-0">{label}</span>
    <div className="flex-1 bg-dark-surface rounded-full h-2.5 overflow-hidden border border-dark-border">
      <div
        className={`h-2.5 rounded-full transition-all ${color}`}
        style={{ width: `${max ? (value / max) * 100 : 0}%` }}
      />
    </div>
    <span className="text-sm font-medium text-dark-text w-8 text-right">
      {value}
    </span>
  </div>
);

const CATEGORY_COLORS = {
  Network: "bg-[#88bfff]",
  Auth: "bg-[#88ff88]",
  Software: "bg-[#b088ff]",
  Hardware: "bg-[#ffb366]",
  Access: "bg-[#a0e7e5]",
  Billing: "bg-[#ff88b3]",
  Email: "bg-[#ffc75c]",
  Security: "bg-[#ff8888]",
  ServiceRequest: "bg-[#88ff88]",
  Database: "bg-[#88bfff]",
};

const PRIORITY_COLORS = {
  Critical: "bg-[#ff8888]",
  High: "bg-[#ffb366]",
  Medium: "bg-[#ffc75c]",
  Low: "bg-[#88ff88]",
};

export default function Analytics({ userRole }) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    ticketsAPI
      .getAnalytics({ user_role: userRole })
      .then((r) => setData(r.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [userRole]);

  if (loading)
    return (
      <div className="text-center py-4 text-dark-text-muted">
        Loading analytics…
      </div>
    );
  if (!data) return null;

  const maxCategory = Math.max(0, ...Object.values(data.by_category ?? {}));
  const maxPriority = Math.max(0, ...Object.values(data.by_priority ?? {}));

  return (
    <div className="space-y-6">
      {/* Summary cards */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-4">
        <StatCard label="Total Tickets" value={data.total} />
        <StatCard
          label="Knowledge Base"
          value={data.knowledge_base_size ?? 0}
          color="text-accent-teal"
        />
        <StatCard label="Open" value={data.open} color="text-[#88bfff]" />
        <StatCard
          label="In Progress"
          value={data.in_progress}
          color="text-[#ffc75c]"
        />
        <StatCard
          label="Resolved"
          value={data.resolved}
          color="text-[#88ff88]"
        />
      </div>

      {/* By category & priority */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Category breakdown */}
        <div className="card-dark p-5">
          <h3 className="font-semibold text-dark-text mb-4 flex items-center gap-2">
            <IconBarChart className="w-5 h-5 text-accent-teal" />
            By Category
          </h3>
          <div className="space-y-3">
            {Object.entries(data.by_category ?? {})
              .sort((a, b) => b[1] - a[1])
              .map(([cat, count]) => (
                <BarRow
                  key={cat}
                  label={cat}
                  value={count}
                  max={maxCategory}
                  color={CATEGORY_COLORS[cat] ?? "bg-dark-text-muted"}
                />
              ))}
            {Object.keys(data.by_category ?? {}).length === 0 && (
              <p className="text-sm text-dark-text-muted">No data yet</p>
            )}
          </div>
        </div>

        {/* Priority breakdown */}
        <div className="card-dark p-5">
          <h3 className="font-semibold text-dark-text mb-4 flex items-center gap-2">
            <IconBarChart className="w-5 h-5 text-accent-teal" />
            By Priority
          </h3>
          <div className="space-y-3">
            {["Critical", "High", "Medium", "Low"].map((p) => (
              <BarRow
                key={p}
                label={p}
                value={data.by_priority?.[p] ?? 0}
                max={maxPriority}
                color={PRIORITY_COLORS[p]}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
