import Badge from "../ui/Badge";
import ProgressBar from "../ui/ProgressBar";
import { priorityColor } from "../../utils/formatters";

export default function SimilarTickets({ tickets = [] }) {
  if (!tickets.length) return null;

  return (
    <div className="card p-4">
      <p className="section-title mb-3">Similar Resolved Tickets</p>
      <div className="flex flex-col gap-3">
        {tickets.map((t) => {
          const pc = priorityColor[t.priority] ?? priorityColor.Medium;
          const simPct = Math.round(t.similarity * 100);
          const simColor =
            t.similarity >= 0.75
              ? "bg-success"
              : t.similarity >= 0.5
                ? "bg-warning"
                : "bg-accent";

          return (
            <div key={t.ticket_id} className="card-2 p-3.5 flex flex-col gap-2">
              <div className="flex items-start justify-between gap-2 flex-wrap">
                <div className="flex items-center gap-2 flex-wrap">
                  <code className="text-xs font-mono text-text-faint">
                    {t.ticket_id}
                  </code>
                  <Badge colors={pc}>{t.priority}</Badge>
                  <Badge>{t.category}</Badge>
                </div>
                <div className="flex items-center gap-1.5">
                  <ProgressBar
                    value={t.similarity}
                    colorClass={simColor}
                    className="w-16"
                  />
                  <span className="text-xs text-text-muted tabular-nums">
                    {simPct}%
                  </span>
                </div>
              </div>
              <p className="text-sm font-medium text-text leading-snug">
                {t.subject}
              </p>
              <p className="text-xs text-text-muted leading-relaxed line-clamp-3">
                <span className="text-text-faint">Solution: </span>
                {t.final_solution}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
