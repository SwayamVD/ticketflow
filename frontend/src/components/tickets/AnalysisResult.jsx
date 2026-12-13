import Badge from "../ui/Badge";
import ProgressBar from "../ui/ProgressBar";
import SimilarTickets from "./SimilarTickets";
import {
  priorityColor,
  statusColor,
  statusLabel,
  pct,
  formatDate,
} from "../../utils/formatters";

function Row({ label, children }) {
  return (
    <div className="flex items-start justify-between gap-4 py-3 border-b border-border-subtle last:border-0">
      <span className="text-xs text-text-faint w-32 flex-shrink-0 pt-0.5">
        {label}
      </span>
      <div className="flex-1 text-sm text-right">{children}</div>
    </div>
  );
}

function ConfidenceBar({ value }) {
  const color =
    value >= 0.75 ? "bg-success" : value >= 0.5 ? "bg-warning" : "bg-danger";
  return (
    <div className="flex items-center gap-2 justify-end">
      <span className="text-sm font-medium">{pct(value)}</span>
      <ProgressBar value={value} colorClass={color} className="w-24" />
    </div>
  );
}

export default function AnalysisResult({ ticket }) {
  const pc = priorityColor[ticket.priority] ?? priorityColor.Medium;
  const sc = statusColor[ticket.status] ?? statusColor.open;

  return (
    <div className="flex flex-col gap-4 animate-slide-up">
      {/* Ticket ID header */}
      <div className="flex items-center justify-between gap-3 flex-wrap">
        <div>
          <span className="section-title">Ticket created</span>
          <h2 className="text-lg font-semibold mt-0.5 leading-snug">
            {ticket.subject}
          </h2>
        </div>
        <code className="text-xs font-mono bg-surface-2 border border-border px-2.5 py-1 rounded-lg text-accent">
          {ticket.ticket_id}
        </code>
      </div>

      {/* Core classification */}
      <div className="card p-4">
        <p className="section-title mb-3">Classification</p>
        <Row label="Category">
          <span className="font-medium">{ticket.category}</span>
        </Row>
        <Row label="Priority">
          <Badge colors={pc}>{ticket.priority}</Badge>
        </Row>
        <Row label="Status">
          <Badge colors={sc}>{statusLabel(ticket.status)}</Badge>
        </Row>
        <Row label="Confidence">
          <ConfidenceBar value={ticket.confidence} />
        </Row>
        <Row label="Submitted">
          <span className="text-text-muted">
            {formatDate(ticket.created_at)}
          </span>
        </Row>
        {ticket.user_email && (
          <Row label="Email">
            <span className="text-text-muted">{ticket.user_email}</span>
          </Row>
        )}
      </div>

      {/* Suggested response */}
      {ticket.suggested_response && (
        <div className="card p-4">
          <p className="section-title mb-3">Suggested Response</p>
          <p className="text-sm text-text-muted whitespace-pre-wrap leading-relaxed">
            {ticket.suggested_response}
          </p>
        </div>
      )}

      {/* Similar tickets */}
      {ticket.similar_tickets?.length > 0 && (
        <SimilarTickets tickets={ticket.similar_tickets} />
      )}
    </div>
  );
}
