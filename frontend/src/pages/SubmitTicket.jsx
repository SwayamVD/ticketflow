import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import TicketForm from "../components/TicketForm.jsx";
import StatusBadge from "../components/StatusBadge.jsx";
import PriorityBadge from "../components/PriorityBadge.jsx";
import SimilarTickets from "../components/SimilarTickets.jsx";
import { IconCheck, IconArrowRight } from "../utils/icons.jsx";

export default function SubmitTicket({ userRole }) {
  const [createdTicket, setCreatedTicket] = useState(null);
  const navigate = useNavigate();

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-dark-text mb-1">
          Submit a Support Ticket
        </h1>
        <p className="text-dark-text-muted text-sm">
          Our AI will automatically classify your issue, assign a priority, and
          check the knowledge base for similar resolved tickets.
        </p>
      </div>

      <div className="card-dark p-6">
        <TicketForm onSuccess={setCreatedTicket} userRole={userRole} />
      </div>

      {/* ── Post-submit result ──────────────────────────────────────── */}
      {createdTicket && (
        <div className="mt-6 space-y-4">
          {/* Classification card */}
          <div className="card-dark p-6 border-l-4 border-accent-teal">
            <h2 className="font-bold text-dark-text mb-4 flex items-center gap-3">
              <IconCheck className="w-5 h-5 text-accent-teal" />
              Ticket Created — AI Analysis
            </h2>
            <div className="grid grid-cols-2 gap-4 text-sm mb-4">
              <div>
                <p className="text-dark-text-muted mb-1 text-xs uppercase tracking-wider">
                  Ticket ID
                </p>
                <p className="font-mono font-semibold text-dark-text">
                  {createdTicket.ticket_id}
                </p>
              </div>
              <div>
                <p className="text-dark-text-muted mb-1 text-xs uppercase tracking-wider">
                  Category
                </p>
                <p className="font-semibold text-dark-text">
                  {createdTicket.category}
                </p>
              </div>
              <div>
                <p className="text-dark-text-muted mb-1 text-xs uppercase tracking-wider">
                  Priority
                </p>
                <PriorityBadge priority={createdTicket.priority} />
              </div>
              <div>
                <p className="text-dark-text-muted mb-1 text-xs uppercase tracking-wider">
                  Status
                </p>
                <StatusBadge status={createdTicket.status} />
              </div>
              <div className="col-span-2">
                <p className="text-dark-text-muted mb-2 text-xs uppercase tracking-wider">
                  ML Confidence
                </p>
                <div className="flex items-center gap-3">
                  <div className="flex-1 bg-dark-surface rounded-full h-2 border border-dark-border">
                    <div
                      className="h-2 rounded-full bg-accent-teal transition-all"
                      style={{
                        width: `${(createdTicket.confidence * 100).toFixed(0)}%`,
                      }}
                    />
                  </div>
                  <span className="text-sm font-medium text-dark-text">
                    {(createdTicket.confidence * 100).toFixed(0)}%
                  </span>
                </div>
              </div>
            </div>
            <button
              onClick={() => navigate(`/tickets/${createdTicket.ticket_id}`)}
              className="text-sm text-accent-teal hover:text-accent-teal-light font-medium flex items-center gap-2 transition-colors"
            >
              View full ticket
              <IconArrowRight className="w-4 h-4" />
            </button>
          </div>

          {/* ── Similar tickets from ChromaDB (if any) ─────────────── */}
          {createdTicket.similar_tickets &&
          createdTicket.similar_tickets.length > 0 ? (
            <SimilarTickets
              similar={createdTicket.similar_tickets}
              title="Possible Solutions Found — Similar Past Tickets"
            />
          ) : (
            <div className="card-dark px-5 py-4 flex items-center gap-3 border-l-4 border-dark-border">
              <div className="text-dark-text-muted">
                <svg
                  className="w-5 h-5"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="1.5"
                >
                  <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <p className="text-sm font-medium text-dark-text">
                  No similar tickets yet
                </p>
                <p className="text-xs text-dark-text-muted">
                  As tickets are resolved with solutions, the knowledge base
                  will grow and start suggesting past fixes for similar issues.
                </p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
