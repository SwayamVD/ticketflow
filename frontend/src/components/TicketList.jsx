import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ticketsAPI } from "../services/api.js";
import PriorityBadge from "./PriorityBadge.jsx";
import StatusBadge from "./StatusBadge.jsx";
import { IconFilter, IconX } from "../utils/icons.jsx";

export default function TicketList({ userRole }) {
  const [tickets, setTickets] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState({
    status: "",
    category: "",
    priority: "",
  });
  const navigate = useNavigate();

  useEffect(() => {
    fetchTickets();
  }, [filter]);

  const fetchTickets = async () => {
    setLoading(true);
    try {
      const params = { user_role: userRole };
      if (filter.status) params.status = filter.status;
      if (filter.category) params.category = filter.category;
      if (filter.priority) params.priority = filter.priority;

      const response = await ticketsAPI.list(params);
      setTickets(response.data);
    } catch (error) {
      console.error("Error fetching tickets:", error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="text-center py-8 text-dark-text-muted">
        Loading tickets…
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {/* Filters */}
      <div className="card-dark p-4 flex flex-wrap gap-3 items-end">
        <select
          value={filter.status}
          onChange={(e) => setFilter({ ...filter, status: e.target.value })}
          className="input-dark text-sm"
        >
          <option value="">All Statuses</option>
          <option value="open">Open</option>
          <option value="in_progress">In Progress</option>
          <option value="resolved">Resolved</option>
          <option value="closed">Closed</option>
        </select>

        <select
          value={filter.category}
          onChange={(e) => setFilter({ ...filter, category: e.target.value })}
          className="input-dark text-sm"
        >
          <option value="">All Categories</option>
          <option value="Network">Network</option>
          <option value="Auth">Auth</option>
          <option value="Software">Software</option>
          <option value="Hardware">Hardware</option>
          <option value="Access">Access</option>
          <option value="Billing">Billing</option>
          <option value="Email">Email</option>
          <option value="Security">Security</option>
          <option value="ServiceRequest">Service Request</option>
          <option value="Database">Database</option>
        </select>

        <select
          value={filter.priority}
          onChange={(e) => setFilter({ ...filter, priority: e.target.value })}
          className="input-dark text-sm"
        >
          <option value="">All Priorities</option>
          <option value="Critical">Critical</option>
          <option value="High">High</option>
          <option value="Medium">Medium</option>
          <option value="Low">Low</option>
        </select>

        <button
          onClick={() => setFilter({ status: "", category: "", priority: "" })}
          className="ml-auto text-dark-text-muted hover:text-dark-text flex items-center gap-2 text-sm transition"
        >
          <IconX className="w-4 h-4" />
          Clear
        </button>
      </div>

      {/* Tickets */}
      {tickets.length === 0 ? (
        <div className="text-center py-12 text-dark-text-muted">
          No tickets found
        </div>
      ) : (
        <div className="space-y-3">
          {tickets.map((ticket) => (
            <div
              key={ticket.ticket_id}
              onClick={() => navigate(`/tickets/${ticket.ticket_id}`)}
              className="card-dark p-4 hover:border-accent-teal transition-all cursor-pointer group"
            >
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-xs font-mono text-dark-text-muted">
                      {ticket.ticket_id}
                    </span>
                    <StatusBadge status={ticket.status} />
                  </div>
                  <h3 className="font-semibold text-dark-text truncate mb-2 group-hover:text-accent-teal transition">
                    {ticket.subject}
                  </h3>
                  <p className="text-sm text-dark-text-muted line-clamp-2">
                    {ticket.description}
                  </p>
                </div>
                <div className="flex flex-col items-end gap-2 flex-shrink-0">
                  <PriorityBadge priority={ticket.priority} />
                  <span className="px-2.5 py-1 bg-dark-surface text-dark-text-muted text-xs rounded border border-dark-border">
                    {ticket.category}
                  </span>
                  <span className="text-xs text-dark-text-muted">
                    {new Date(ticket.created_at).toLocaleDateString()}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
