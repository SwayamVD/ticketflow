import React, { useState, useEffect } from "react";
import toast from "react-hot-toast";
import { ticketsAPI } from "../services/api.js";
import PriorityBadge from "./PriorityBadge.jsx";
import StatusBadge from "./StatusBadge.jsx";
import SimilarTickets from "./SimilarTickets.jsx";
import OllamaAnalysis from "./OllamaAnalysis.jsx";
import { IconArrowRight, IconCopy, IconRefresh } from "../utils/icons.jsx";

const NEXT_STATUS = {
  open: "in_progress",
  in_progress: null, // in_progress → resolved via the resolve form
  resolved: "closed",
};

const NEXT_LABEL = {
  open: "Mark In Progress",
  resolved: "Close Ticket",
};

export default function TicketDetail({ ticket: initial, userRole }) {
  const [ticket, setTicket] = useState(initial);
  const [updating, setUpdating] = useState(false);

  // Resolve flow
  const [showResolveForm, setShowResolveForm] = useState(false);
  const [finalSolution, setFinalSolution] = useState("");
  const [resolving, setResolving] = useState(false);

  // Similar tickets from ChromaDB (loaded on demand for the view page)
  const [similar, setSimilar] = useState([]);
  const [loadingSimilar, setLoadingSimilar] = useState(false);
  const [similarLoaded, setSimilarLoaded] = useState(false);

  const handleStatusUpdate = async () => {
    const nextStatus = NEXT_STATUS[ticket.status];
    if (!nextStatus) return;

    setUpdating(true);
    try {
      await ticketsAPI.updateStatus(ticket.ticket_id, nextStatus);
      setTicket((t) => ({ ...t, status: nextStatus }));
      toast.success(`Status updated to "${nextStatus.replace("_", " ")}"`);
    } catch (err) {
      toast.error("Failed to update status");
      console.error(err);
    } finally {
      setUpdating(false);
    }
  };

  const handleResolve = async (e) => {
    e.preventDefault();
    if (finalSolution.trim().length < 10) {
      toast.error("Please enter a meaningful solution (min 10 characters)");
      return;
    }
    setResolving(true);
    try {
      const res = await ticketsAPI.resolveTicket(
        ticket.ticket_id,
        finalSolution.trim(),
        userRole,
      );
      setTicket((t) => ({
        ...t,
        status: "resolved",
        final_solution: finalSolution.trim(),
        resolved_at: new Date().toISOString(),
        updated_at: new Date().toISOString(),
      }));
      setShowResolveForm(false);
      toast.success(
        `✅ Ticket resolved! Knowledge base now has ${res.data.knowledge_base_size} solution${res.data.knowledge_base_size !== 1 ? "s" : ""}.`,
      );
    } catch (err) {
      toast.error(err.response?.data?.detail || "Failed to resolve ticket");
      console.error(err);
    } finally {
      setResolving(false);
    }
  };

  const loadSimilar = async () => {
    if (similarLoaded) return;
    setLoadingSimilar(true);
    try {
      const res = await ticketsAPI.searchSimilar(
        ticket.subject,
        ticket.description,
        3,
      );
      setSimilar(res.data.results);
    } catch (err) {
      console.error("Similar search failed:", err);
    } finally {
      setLoadingSimilar(false);
      setSimilarLoaded(true);
    }
  };

  return (
    <div className="space-y-5">
      {/* ── Header card ──────────────────────────────────────────────── */}
      <div className="card-dark p-6">
        <div className="flex flex-wrap items-start justify-between gap-4 mb-4">
          <div>
            <p className="text-xs font-mono text-dark-text-muted mb-2">
              {ticket.ticket_id}
            </p>
            <h2 className="text-2xl font-bold text-dark-text">
              {ticket.subject}
            </h2>
          </div>
          <div className="flex items-center gap-2">
            <PriorityBadge priority={ticket.priority} />
            <StatusBadge status={ticket.status} />
          </div>
        </div>

        {/* Meta grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-sm mb-5 py-4 border-y border-dark-border">
          <div>
            <p className="text-dark-text-muted text-xs mb-1 uppercase tracking-wider">
              Category
            </p>
            <p className="font-medium text-dark-text">{ticket.category}</p>
          </div>
          <div>
            <p className="text-dark-text-muted text-xs mb-1 uppercase tracking-wider">
              ML Confidence
            </p>
            <p className="font-medium text-dark-text">
              {(ticket.confidence * 100).toFixed(0)}%
            </p>
          </div>
          <div>
            <p className="text-dark-text-muted text-xs mb-1 uppercase tracking-wider">
              Created
            </p>
            <p className="font-medium text-dark-text">
              {new Date(ticket.created_at).toLocaleString()}
            </p>
          </div>
          <div>
            <p className="text-dark-text-muted text-xs mb-1 uppercase tracking-wider">
              Updated
            </p>
            <p className="font-medium text-dark-text">
              {new Date(ticket.updated_at).toLocaleString()}
            </p>
          </div>
        </div>

        {/* Description */}
        <p className="text-dark-text whitespace-pre-wrap leading-relaxed">
          {ticket.description}
        </p>

        {ticket.user_email && (
          <p className="mt-4 text-sm text-dark-text-muted">
            <span className="font-medium">Email:</span> {ticket.user_email}
          </p>
        )}

        {/* ── Action buttons ─────────────────────────────────────────── */}
        <div className="mt-6 flex flex-wrap gap-3">
          {/* Support Engineer only: open → in_progress */}
          {userRole === "support_engineer" && ticket.status === "open" && (
            <button
              onClick={handleStatusUpdate}
              disabled={updating}
              className="btn-primary"
            >
              {updating ? "Updating…" : "Mark In Progress"}
            </button>
          )}

          {/* Support Engineer only: in_progress → resolve (with solution) */}
          {userRole === "support_engineer" &&
            ticket.status === "in_progress" &&
            !showResolveForm && (
              <button
                onClick={() => setShowResolveForm(true)}
                className="btn-primary"
              >
                Mark Resolved
              </button>
            )}

          {/* Support Engineer only: resolved → closed */}
          {userRole === "support_engineer" && ticket.status === "resolved" && (
            <button
              onClick={handleStatusUpdate}
              disabled={updating}
              className="btn-secondary"
            >
              {updating ? "Updating…" : "Close Ticket"}
            </button>
          )}

          {/* Support Engineer only: Find similar */}
          {userRole === "support_engineer" && !similarLoaded && (
            <button
              onClick={loadSimilar}
              disabled={loadingSimilar}
              className="btn-secondary flex items-center gap-2"
            >
              <IconRefresh className="w-4 h-4" />
              {loadingSimilar ? "Searching…" : "Find Similar Tickets"}
            </button>
          )}

          {/* Normal users can only find similar tickets */}
          {userRole === "normal_user" && !similarLoaded && (
            <button
              onClick={loadSimilar}
              disabled={loadingSimilar}
              className="btn-secondary flex items-center gap-2"
            >
              <IconRefresh className="w-4 h-4" />
              {loadingSimilar ? "Searching…" : "Find Similar Solutions"}
            </button>
          )}
        </div>

        {/* ── Resolve form ───────────────────────────────────────────── */}
        {userRole === "support_engineer" &&
          showResolveForm &&
          ticket.status === "in_progress" && (
            <form onSubmit={handleResolve} className="mt-5 space-y-3">
              <div>
                <label className="block text-sm font-medium text-dark-text mb-2">
                  Final Solution <span className="text-[#ff8888]">*</span>
                </label>
                <p className="text-xs text-dark-text-muted mb-3">
                  Describe exactly what resolved this ticket. This will be
                  stored in the knowledge base and surfaced for similar future
                  tickets.
                </p>
                <textarea
                  value={finalSolution}
                  onChange={(e) => setFinalSolution(e.target.value)}
                  rows={5}
                  required
                  placeholder="e.g. The VPN certificate had expired. I renewed it via the admin panel at Settings → Certificates → Renew and pushed the config to the user's device. Issue resolved after reconnect."
                  className="input-dark w-full resize-none"
                />
                <p
                  className={`text-xs mt-2 ${finalSolution.length < 10 ? "text-[#ff8888]" : "text-dark-text-muted"}`}
                >
                  {finalSolution.length} characters (min 10)
                </p>
              </div>
              <div className="flex gap-3">
                <button
                  type="submit"
                  disabled={resolving}
                  className="btn-primary"
                >
                  {resolving ? "Saving…" : "Confirm Resolution"}
                </button>
                <button
                  type="button"
                  onClick={() => setShowResolveForm(false)}
                  className="btn-secondary"
                >
                  Cancel
                </button>
              </div>
            </form>
          )}
      </div>

      {/* ── Final solution (already resolved) ────────────────────────── */}
      {ticket.final_solution && (
        <div className="card-dark p-5 border-l-4 border-accent-teal">
          <div className="flex items-center gap-2 mb-3">
            <h3 className="font-semibold text-dark-text">Resolution</h3>
            {ticket.resolved_at && (
              <span className="ml-auto text-xs text-dark-text-muted">
                {new Date(ticket.resolved_at).toLocaleString()}
              </span>
            )}
          </div>
          <pre className="text-sm text-dark-text whitespace-pre-wrap font-sans leading-relaxed">
            {ticket.final_solution}
          </pre>
          <button
            onClick={() => {
              navigator.clipboard.writeText(ticket.final_solution);
              toast.success("Copied to clipboard");
            }}
            className="mt-3 text-xs text-accent-teal hover:text-accent-teal-light font-medium flex items-center gap-2 transition"
          >
            <IconCopy className="w-4 h-4" />
            Copy to clipboard
          </button>
        </div>
      )}

      {/* ── Similar tickets from ChromaDB ─────────────────────────────── */}
      {similarLoaded && (
        <SimilarTickets
          similar={similar}
          title="Similar Past Tickets — Knowledge Base"
        />
      )}
      {similarLoaded && similar.length === 0 && (
        <p className="text-sm text-dark-text-muted text-center py-3">
          No similar resolved tickets found in the knowledge base yet.
        </p>
      )}

      {/* ── Ollama AI Analysis (3 agents) ─────────────────────────────── */}
      <OllamaAnalysis
        ticketId={ticket.ticket_id}
        analysis={ticket.ollama_analysis ?? null}
        userRole={userRole}
      />
    </div>
  );
}
