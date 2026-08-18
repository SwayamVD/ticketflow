import React, { useState } from "react";
import toast from "react-hot-toast";
import { ticketsAPI } from "../services/api.js";
import { IconLoader } from "../utils/icons.jsx";

export default function TicketForm({ onSuccess, userRole }) {
  const [formData, setFormData] = useState({
    subject: "",
    description: "",
    user_email: "",
  });
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (formData.description.length < 20) {
      toast.error("Description must be at least 20 characters");
      return;
    }
    setLoading(true);
    try {
      const payload = {
        subject: formData.subject,
        description: formData.description,
        user_role: userRole,
        ...(formData.user_email && { user_email: formData.user_email }),
      };
      const response = await ticketsAPI.create(payload);
      toast.success(`Ticket ${response.data.ticket_id} created successfully!`);
      setFormData({ subject: "", description: "", user_email: "" });
      if (onSuccess) onSuccess(response.data);
    } catch (err) {
      console.error("Error creating ticket:", err);
      toast.error(err.response?.data?.detail || "Failed to create ticket");
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      {/* Subject */}
      <div>
        <label className="block text-sm font-medium text-dark-text mb-2">
          Subject <span className="text-[#ff8888]">*</span>
        </label>
        <input
          type="text"
          name="subject"
          value={formData.subject}
          onChange={handleChange}
          required
          minLength={5}
          maxLength={200}
          placeholder="Brief description of your issue"
          className="input-dark w-full"
        />
      </div>

      {/* Description */}
      <div>
        <label className="block text-sm font-medium text-dark-text mb-2">
          Description <span className="text-[#ff8888]">*</span>
        </label>
        <textarea
          name="description"
          value={formData.description}
          onChange={handleChange}
          required
          minLength={20}
          rows={6}
          placeholder="Provide detailed information about your issue — the more detail, the better we can help."
          className="input-dark w-full resize-none"
        />
        <p
          className={`text-xs mt-2 ${formData.description.length < 20 ? "text-[#ff8888]" : "text-dark-text-muted"}`}
        >
          {formData.description.length} / 5000 characters (min 20)
        </p>
      </div>

      {/* Email */}
      <div>
        <label className="block text-sm font-medium text-dark-text mb-2">
          Email <span className="text-dark-text-muted">(optional)</span>
        </label>
        <input
          type="email"
          name="user_email"
          value={formData.user_email}
          onChange={handleChange}
          placeholder="you@example.com"
          className="input-dark w-full"
        />
      </div>

      <button
        type="submit"
        disabled={loading}
        className="btn-primary w-full flex items-center justify-center gap-2"
      >
        {loading ? (
          <>
            <IconLoader className="w-4 h-4 animate-spin" />
            Analysing &amp; submitting…
          </>
        ) : (
          "Submit Ticket"
        )}
      </button>
    </form>
  );
}
