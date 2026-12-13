import StatCard from "../ui/StatCard";

export default function StatsGrid({ analytics }) {
  if (!analytics) return null;
  const { total, open, in_progress, resolved, closed, knowledge_base_size } =
    analytics;

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
      <StatCard label="Total" value={total} />
      <StatCard label="Open" value={open} accent="text-info" />
      <StatCard label="In Progress" value={in_progress} accent="text-warning" />
      <StatCard label="Resolved" value={resolved} accent="text-success" />
      <StatCard label="Closed" value={closed} accent="text-text-faint" />
      <StatCard
        label="KB Size"
        value={knowledge_base_size}
        sub="resolved in ChromaDB"
        accent="text-accent"
      />
    </div>
  );
}
