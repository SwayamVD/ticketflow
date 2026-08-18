import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { ticketsAPI } from "../services/api.js";
import TicketDetail from "../components/TicketDetail.jsx";
import { IconArrowRight } from "../utils/icons.jsx";

export default function TicketView({ userRole }) {
  const { ticketId } = useParams();
  const navigate = useNavigate();
  const [ticket, setTicket] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    ticketsAPI
      .get(ticketId)
      .then((r) => setTicket(r.data))
      .catch((err) => {
        console.error(err);
        setError(err.response?.data?.detail || "Ticket not found");
      })
      .finally(() => setLoading(false));
  }, [ticketId]);

  if (loading) {
    return (
      <div className="text-center py-12 text-dark-text-muted">
        Loading ticket…
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-2xl mx-auto text-center py-12">
        <p className="text-[#ff8888] mb-4">{error}</p>
        <button
          onClick={() => navigate("/dashboard")}
          className="text-accent-teal hover:text-accent-teal-light transition flex items-center justify-center gap-2 mx-auto"
        >
          <IconArrowRight className="w-4 h-4 rotate-180" />
          Back to Dashboard
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto">
      <button
        onClick={() => navigate("/dashboard")}
        className="mb-4 text-sm text-dark-text-muted hover:text-dark-text transition flex items-center gap-1"
      >
        <IconArrowRight className="w-4 h-4 rotate-180" />
        Back to Dashboard
      </button>

      {ticket && <TicketDetail ticket={ticket} userRole={userRole} />}
    </div>
  );
}
