import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import toast from "react-hot-toast";
import Badge from "../components/ui/Badge";
import Spinner from "../components/ui/Spinner";
import ProgressBar from "../components/ui/ProgressBar";
import SimilarTickets from "../components/tickets/SimilarTickets";
import OllamaPanel from "../components/tickets/OllamaPanel";
import { getTicket, updateStatus, resolveTicket } from "../api/tickets";
import {
  priorityColor,
  statusColor,
  statusLabel,
  pct,
  formatDate,
  timeAgo,
} from "../utils/formatters";

const STATUSES = ["open", "in_progress", "resolved", "closed"];

function InfoRow({ label, children }) {
  return (
    <div className="flex items-start gap-4 py-3 border-b border-border-subtle last:border-0">
      <span className="text-xs text-text-faint w-36 flex-shrink-0 pt-0.5">
        {label}
      </span>
      <div className="flex-1 text-sm">{children}</div>
    </div>
  );
}

export default function TicketDetail() {
  const { ticketId } = useParams();
  const [ticket, setTicket] = useState(null);
  const [loading, setLoading] = useState(true);
  const [statusLoading, setStatusLoading] = useState(false);
  const [resolveLoading, setResolveLoading] = useState(false);
  const [solution, setSolution] = useState("");
  const [showResolveForm, setShowResolveForm] = useState(false);

  async function load() {
    setLoading(true);
    try {
      const t = await getTicket(ticketId);
      setTicket(t);
    } catch {
      toast.error("Ticket not found.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, [ticketId]);

  async function handleStatusChange(status) {
    setStatusLoading(true);
    try {
      await updateStatus(ticketId, status);
      setTicket((p) => ({ ...p, status }));
      toast.success(`Status updated to ${statusLabel(status)}`);
    } catch (err) {
      toast.error(err.response?.data?.detail ?? "Failed to update status.");
    } finally {
      setStatusLoading(false);
    }
  }

  async function handleResolve() {
    if (solution.trim().length < 10) {
      toast.error("Solution must be at least 10 characters.");
      return;
    }
    setResolveLoading(true);
    try {
      await resolveTicket(ticketId, solution);
      toast.success("Ticket resolved and indexed in knowledge base.");
      setShowResolveForm(false);
      load();
    } catch (err) {
      toast.error(err.response?.data?.detail ?? "Failed to resolve ticket.");
    } finally {
      setResolveLoading(false);
    }
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-24 gap-3">
        <Spinner size="xl" />
      </div>
    );
  }

  if (!ticket) return null;

  const pc = priorityColor[ticket.priority] ?? priorityColor.Medium;
  const sc = statusColor[ticket.status] ?? statusColor.open;
  const confColor =
    ticket.confidence >= 0.75
      ? "bg-success"
      : ticket.confidence >= 0.5
        ? "bg-warning"
        : "bg-danger";

  return (
    <div className="max-w-3xl mx-auto flex flex-col gap-6">
      {/* Back */}
      <Link to="/dashboard" className="btn-ghost self-start -ml-1">
        <svg
          className="w-4 h-4"
          viewBox="0 0 16 16"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
        >
          <path
            d="M10 3L5 8l5 5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        Back to Dashboard
      </Link>

      {/* Header */}
      <div className="flex items-start justify-between gap-4 flex-wrap">
        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-semibold leading-snug">
            {ticket.subject}
          </h1>
          <div className="flex items-center gap-2 mt-2 flex-wrap">
            <code className="text-xs font-mono bg-surface-2 border border-border px-2 py-0.5 rounded text-accent">
              {ticket.ticket_id}
            </code>
            <Badge colors={pc}>{ticket.priority}</Badge>
            <Badge colors={sc}>{statusLabel(ticket.status)}</Badge>
            <span className="text-xs text-text-faint">
              {timeAgo(ticket.created_at)}
            </span>
          </div>
        </div>
      </div>

      {/* Core info */}
      <div className="card p-5">
        <p className="section-title mb-3">Details</p>
        <InfoRow label="Category">
          <span className="font-medium">{ticket.category}</span>
        </InfoRow>
        <InfoRow label="Confidence">
          <div className="flex items-center gap-2">
            <span className="font-medium">{pct(ticket.confidence)}</span>
            <ProgressBar
              value={ticket.confidence}
              colorClass={confColor}
              className="w-28"
            />
          </div>
        </InfoRow>
        <InfoRow label="Created">
          <span className="text-text-muted">
            {formatDate(ticket.created_at)}
          </span>
        </InfoRow>
        {ticket.resolved_at && (
          <InfoRow label="Resolved">
            <span className="text-text-muted">
              {formatDate(ticket.resolved_at)}
            </span>
          </InfoRow>
        )}
        {ticket.user_email && (
          <InfoRow label="Email">
            <span className="text-text-muted">{ticket.user_email}</span>
          </InfoRow>
        )}
      </div>

      {/* Description */}
      <div className="card p-5">
        <p className="section-title mb-3">Description</p>
        <p className="text-sm text-text-muted whitespace-pre-wrap leading-relaxed">
          {ticket.description}
        </p>
      </div>

      {/* Suggested response */}
      {ticket.suggested_response && (
        <div className="card p-5">
          <p className="section-title mb-3">Suggested Response</p>
          <p className="text-sm text-text-muted whitespace-pre-wrap leading-relaxed">
            {ticket.suggested_response}
          </p>
        </div>
      )}

      {/* Final solution (if resolved) */}
      {ticket.final_solution && (
        <div className="card p-5 border-success/20">
          <div className="flex items-center gap-2 mb-3">
            <span className="w-1.5 h-1.5 rounded-full bg-success" />
            <p className="section-title">Final Solution</p>
          </div>
          <p className="text-sm text-text-muted whitespace-pre-wrap leading-relaxed">
            {ticket.final_solution}
          </p>
        </div>
      )}

      {/* Similar tickets */}
      {ticket.similar_tickets?.length > 0 && (
        <SimilarTickets tickets={ticket.similar_tickets} />
      )}

      {/* Actions */}
      <div className="card p-5">
        <p className="section-title mb-4">Actions</p>

        {/* Status transition */}
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-xs text-text-faint">Set status:</span>
          {STATUSES.filter((s) => s !== ticket.status).map((s) => (
            <button
              key={s}
              className="btn-secondary text-xs py-1.5"
              onClick={() => handleStatusChange(s)}
              disabled={statusLoading}
            >
              {statusLoading ? <Spinner size="sm" /> : statusLabel(s)}
            </button>
          ))}
        </div>

        {/* Resolve with solution */}
        {ticket.status !== "resolved" && ticket.status !== "closed" && (
          <div className="mt-4 divider pt-4">
            {!showResolveForm ? (
              <button
                className="btn-primary text-sm"
                onClick={() => setShowResolveForm(true)}
              >
                Resolve with Solution
              </button>
            ) : (
              <div className="flex flex-col gap-3">
                <label className="label">Final Solution</label>
                <textarea
                  className="textarea min-h-[100px]"
                  placeholder="Describe what fixed this ticket — this will be indexed in the knowledge base for future similar tickets."
                  value={solution}
                  onChange={(e) => setSolution(e.target.value)}
                  rows={4}
                />
                <div className="flex gap-2">
                  <button
                    className="btn-primary"
                    onClick={handleResolve}
                    disabled={resolveLoading}
                  >
                    {resolveLoading ? (
                      <>
                        <Spinner size="sm" /> Resolving…
                      </>
                    ) : (
                      "Confirm Resolve"
                    )}
                  </button>
                  <button
                    className="btn-ghost"
                    onClick={() => setShowResolveForm(false)}
                  >
                    Cancel
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* AI Analysis */}
      <div className="card p-5">
        <OllamaPanel
          ticketId={ticket.ticket_id}
          existing={ticket.ollama_analysis}
        />
      </div>
    </div>
  );
}
