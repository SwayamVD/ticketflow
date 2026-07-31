import React, { useState } from "react";
import toast from "react-hot-toast";
import { IconChevronDown, IconChevronUp, IconCopy } from "../utils/icons.jsx";

/**
 * Renders a list of semantically similar resolved tickets retrieved from ChromaDB.
 *
 * Props:
 *   similar  — array of { ticket_id, subject, category, priority, final_solution, similarity }
 *   title    — optional heading override
 */
export default function SimilarTickets({ similar = [], title }) {
  const [expanded, setExpanded] = useState(null); // ticket_id of open card

  if (!similar || similar.length === 0) return null;

  const toggle = (id) => setExpanded((prev) => (prev === id ? null : id));

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    toast.success("Solution copied to clipboard");
  };

  const similarityColor = (score) => {
    if (score >= 0.75) return "text-[#a0e7e5] bg-[#2a4a3d]";
    if (score >= 0.55) return "text-[#ffc75c] bg-[#4a4030]";
    return "text-[#ffb366] bg-[#4a3a2a]";
  };

  const similarityLabel = (score) => {
    if (score >= 0.75) return "High match";
    if (score >= 0.55) return "Good match";
    return "Partial match";
  };

  return (
    <div className="card-dark p-5 border-l-4 border-accent-teal">
      {/* Header */}
      <div className="flex items-center gap-2 mb-4">
        <h3 className="font-semibold text-dark-text">
          {title ?? "Similar Past Tickets — Solutions from Knowledge Base"}
        </h3>
        <span className="ml-auto text-xs bg-dark-surface text-dark-text-muted px-2.5 py-1 rounded-full font-medium border border-dark-border">
          {similar.length} found
        </span>
      </div>

      <p className="text-xs text-dark-text-muted mb-4">
        These resolved tickets are semantically similar to the current issue.
        Their solutions may help resolve this ticket faster.
      </p>

      <div className="space-y-3">
        {similar.map((ticket) => {
          const isOpen = expanded === ticket.ticket_id;
          return (
            <div key={ticket.ticket_id} className="card-dark overflow-hidden">
              {/* Card header — always visible */}
              <button
                onClick={() => toggle(ticket.ticket_id)}
                className="w-full text-left px-4 py-3 flex items-start gap-3 hover:bg-dark-hover transition-colors"
              >
                {/* Similarity badge */}
                <span
                  className={`shrink-0 text-xs font-semibold px-2.5 py-1 rounded-full mt-0.5 ${similarityColor(ticket.similarity)}`}
                >
                  {(ticket.similarity * 100).toFixed(0)}%
                </span>

                <div className="flex-1 min-w-0">
                  <p className="font-medium text-dark-text text-sm truncate">
                    {ticket.subject}
                  </p>
                  <div className="flex items-center gap-2 mt-1 flex-wrap">
                    <span className="text-xs text-dark-text-muted font-mono">
                      {ticket.ticket_id}
                    </span>
                    <span className="text-xs text-dark-border">·</span>
                    <span className="text-xs text-dark-text-muted">
                      {ticket.category}
                    </span>
                    <span className="text-xs text-dark-border">·</span>
                    <span
                      className={`text-xs font-medium ${similarityColor(ticket.similarity)}`}
                    >
                      {similarityLabel(ticket.similarity)}
                    </span>
                  </div>
                </div>

                <span className="text-dark-text-muted shrink-0 mt-1">
                  {isOpen ? (
                    <IconChevronUp className="w-4 h-4" />
                  ) : (
                    <IconChevronDown className="w-4 h-4" />
                  )}
                </span>
              </button>

              {/* Expanded solution */}
              {isOpen && (
                <div className="px-4 pb-4 border-t border-dark-border pt-3">
                  <p className="text-xs font-semibold text-dark-text-muted uppercase tracking-wide mb-2">
                    Previous Solution
                  </p>
                  <div className="bg-dark-surface rounded-lg p-3 border border-dark-border">
                    <pre className="text-sm text-dark-text whitespace-pre-wrap font-sans leading-relaxed">
                      {ticket.final_solution}
                    </pre>
                  </div>
                  <button
                    onClick={() => copyToClipboard(ticket.final_solution)}
                    className="mt-2 text-xs text-accent-teal hover:text-accent-teal-light font-medium flex items-center gap-1.5 transition"
                  >
                    <IconCopy className="w-4 h-4" />
                    Copy solution
                  </button>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
