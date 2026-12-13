import { useState } from "react";
import toast from "react-hot-toast";
import TicketForm from "../components/tickets/TicketForm";
import AnalysisResult from "../components/tickets/AnalysisResult";
import OllamaPanel from "../components/tickets/OllamaPanel";
import { submitTicket } from "../api/tickets";

export default function Submit() {
  const [loading, setLoading] = useState(false);
  const [ticket, setTicket] = useState(null);

  async function handleSubmit(form) {
    setLoading(true);
    setTicket(null);
    try {
      const result = await submitTicket(form);
      setTicket(result);
      toast.success(`Ticket ${result.ticket_id} created`);
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (typeof detail === "string") {
        toast.error(detail);
      } else if (Array.isArray(detail)) {
        toast.error(detail.map((d) => d.msg).join(", "));
      } else {
        toast.error("Failed to submit ticket. Is the backend running?");
      }
    } finally {
      setLoading(false);
    }
  }

  function handleReset() {
    setTicket(null);
  }

  return (
    <div className="max-w-2xl mx-auto flex flex-col gap-6">
      {/* Page heading */}
      <div>
        <h1 className="text-2xl font-semibold tracking-tight">
          Submit a Ticket
        </h1>
        <p className="text-sm text-text-muted mt-1">
          Describe your issue — the system will classify it, assign priority,
          and search for similar past resolutions.
        </p>
      </div>

      {!ticket ? (
        /* Form */
        <div className="card p-6">
          <TicketForm onSubmit={handleSubmit} loading={loading} />
        </div>
      ) : (
        /* Result */
        <>
          <AnalysisResult ticket={ticket} />

          {/* AI deep analysis */}
          <div className="card p-5">
            <OllamaPanel
              ticketId={ticket.ticket_id}
              existing={ticket.ollama_analysis}
            />
          </div>

          {/* Submit another */}
          <button className="btn-secondary self-start" onClick={handleReset}>
            ← Submit another ticket
          </button>
        </>
      )}
    </div>
  );
}
