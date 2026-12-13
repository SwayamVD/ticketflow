import { useState } from "react";
import Spinner from "../ui/Spinner";

export default function TicketForm({ onSubmit, loading }) {
  const [form, setForm] = useState({
    subject: "",
    description: "",
    user_email: "",
  });
  const [errors, setErrors] = useState({});

  function validate() {
    const e = {};
    if (form.subject.trim().length < 5)
      e.subject = "Subject must be at least 5 characters.";
    if (form.description.trim().length < 20)
      e.description = "Description must be at least 20 characters.";
    if (form.user_email && !form.user_email.includes("@"))
      e.user_email = "Enter a valid email.";
    setErrors(e);
    return Object.keys(e).length === 0;
  }

  function handleSubmit(e) {
    e.preventDefault();
    if (!validate()) return;
    onSubmit(form);
  }

  const field = (key, value) => {
    setForm((p) => ({ ...p, [key]: value }));
    if (errors[key]) setErrors((p) => ({ ...p, [key]: undefined }));
  };

  const charCount = form.description.length;
  const descColor =
    charCount > 4800
      ? "text-danger"
      : charCount > 4000
        ? "text-warning"
        : "text-text-faint";

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
      {/* Subject */}
      <div>
        <label className="label" htmlFor="subject">
          Subject
        </label>
        <input
          id="subject"
          className={`input ${errors.subject ? "border-danger focus:border-danger focus:ring-danger/20" : ""}`}
          placeholder="Brief summary of the issue"
          value={form.subject}
          onChange={(e) => field("subject", e.target.value)}
          disabled={loading}
          maxLength={200}
        />
        {errors.subject && (
          <p className="mt-1 text-xs text-danger">{errors.subject}</p>
        )}
      </div>

      {/* Description */}
      <div>
        <label className="label" htmlFor="description">
          Description
        </label>
        <textarea
          id="description"
          className={`textarea min-h-[140px] ${errors.description ? "border-danger focus:border-danger focus:ring-danger/20" : ""}`}
          placeholder="Describe the issue in detail — what happened, when it started, what you've tried…"
          value={form.description}
          onChange={(e) => field("description", e.target.value)}
          disabled={loading}
          maxLength={5000}
          rows={6}
        />
        <div className="flex justify-between mt-1">
          {errors.description ? (
            <p className="text-xs text-danger">{errors.description}</p>
          ) : (
            <span />
          )}
          <span className={`text-xs ${descColor}`}>{charCount}/5000</span>
        </div>
      </div>

      {/* Email (optional) */}
      <div>
        <label className="label" htmlFor="email">
          Email <span className="text-text-faint font-normal">(optional)</span>
        </label>
        <input
          id="email"
          type="email"
          className={`input ${errors.user_email ? "border-danger focus:border-danger focus:ring-danger/20" : ""}`}
          placeholder="you@company.com"
          value={form.user_email}
          onChange={(e) => field("user_email", e.target.value)}
          disabled={loading}
        />
        {errors.user_email && (
          <p className="mt-1 text-xs text-danger">{errors.user_email}</p>
        )}
      </div>

      <button
        type="submit"
        className="btn-primary self-start"
        disabled={loading}
      >
        {loading ? (
          <>
            <Spinner size="sm" /> Analysing…
          </>
        ) : (
          "Submit Ticket"
        )}
      </button>
    </form>
  );
}
