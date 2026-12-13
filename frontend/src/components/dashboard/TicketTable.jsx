import { Link } from "react-router-dom";
import Badge from "../ui/Badge";
import {
  priorityColor,
  statusColor,
  statusLabel,
  timeAgo,
} from "../../utils/formatters";

const STATUSES = ["", "open", "in_progress", "resolved", "closed"];
const PRIORITIES = ["", "Critical", "High", "Medium", "Low"];

export default function TicketTable({ tickets, filters, onFilterChange }) {
  return (
    <div className="card flex flex-col">
      {/* Filter bar */}
      <div className="flex items-center gap-3 p-4 border-b border-border-subtle flex-wrap">
        <p className="section-title mr-2">Tickets</p>

        <select
          className="input w-auto text-xs py-1.5 px-2.5"
          value={filters.status ?? ""}
          onChange={(e) =>
            onFilterChange({ status: e.target.value || undefined })
          }
        >
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s ? statusLabel(s) : "All statuses"}
            </option>
          ))}
        </select>

        <select
          className="input w-auto text-xs py-1.5 px-2.5"
          value={filters.priority ?? ""}
          onChange={(e) =>
            onFilterChange({ priority: e.target.value || undefined })
          }
        >
          {PRIORITIES.map((p) => (
            <option key={p} value={p}>
              {p || "All priorities"}
            </option>
          ))}
        </select>

        <span className="ml-auto text-xs text-text-faint">
          {tickets.length} tickets
        </span>
      </div>

      {/* Table */}
      <div className="overflow-x-auto">
        {tickets.length === 0 ? (
          <p className="text-sm text-text-faint text-center py-10">
            No tickets match the filters.
          </p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border-subtle">
                {[
                  "ID",
                  "Subject",
                  "Category",
                  "Priority",
                  "Status",
                  "Submitted",
                ].map((h) => (
                  <th
                    key={h}
                    className="text-left text-xs font-semibold text-text-faint px-4 py-3 whitespace-nowrap"
                  >
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {tickets.map((t) => {
                const pc = priorityColor[t.priority] ?? priorityColor.Medium;
                const sc = statusColor[t.status] ?? statusColor.open;
                return (
                  <tr
                    key={t.ticket_id}
                    className="border-b border-border-subtle last:border-0 hover:bg-surface-2 transition-colors"
                  >
                    <td className="px-4 py-3 whitespace-nowrap">
                      <Link
                        to={`/tickets/${t.ticket_id}`}
                        className="font-mono text-xs text-accent hover:underline"
                      >
                        {t.ticket_id}
                      </Link>
                    </td>
                    <td className="px-4 py-3 max-w-xs">
                      <Link
                        to={`/tickets/${t.ticket_id}`}
                        className="hover:text-accent transition-colors line-clamp-1"
                      >
                        {t.subject}
                      </Link>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-text-muted">
                      {t.category}
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <Badge colors={pc}>{t.priority}</Badge>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap">
                      <Badge colors={sc}>{statusLabel(t.status)}</Badge>
                    </td>
                    <td className="px-4 py-3 whitespace-nowrap text-text-faint">
                      {timeAgo(t.created_at)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
