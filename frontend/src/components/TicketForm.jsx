import React, { useState, useRef, useCallback } from "react";
import { createTicket, classifyTicket } from "../api/ticketService";

const CATEGORIES = ["billing", "technical", "account", "general"];
const PRIORITIES = ["low", "medium", "high", "critical"];

const INITIAL_FORM = {
  title: "",
  description: "",
  category: "general",
  priority: "medium",
};

/**
 * Ticket creation form with LLM-powered auto-classification.
 *
 * Behaviour:
 *  - As the user types a description, a debounced call (1.5s) hits /classify/
 *  - On description blur, an immediate classify call fires
 *  - The returned suggestions pre-fill category & priority dropdowns
 *  - The user can accept or override before submitting
 *  - On successful submission, the form clears and parent is notified
 */
function TicketForm({ onTicketCreated }) {
  const [form, setForm] = useState(INITIAL_FORM);
  const [classifying, setClassifying] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState("");
  const [errorMsg, setErrorMsg] = useState("");
  const debounceRef = useRef(null);

  // ── Generic field change ────────────────────────────────────────────

  const handleChange = useCallback((e) => {
    const { name, value } = e.target;
    setForm((prev) => ({ ...prev, [name]: value }));
    setSuccessMsg("");
    setErrorMsg("");
  }, []);

  // ── LLM classify helper ─────────────────────────────────────────────

  const runClassify = useCallback(async (description) => {
    if (description.trim().length < 10) return;
    setClassifying(true);
    try {
      const result = await classifyTicket(description);
      if (result) {
        setForm((prev) => ({
          ...prev,
          category: result.suggested_category || prev.category,
          priority: result.suggested_priority || prev.priority,
        }));
      }
    } finally {
      setClassifying(false);
    }
  }, []);

  // ── Description change — debounced classify ─────────────────────────

  const handleDescriptionChange = useCallback(
    (e) => {
      handleChange(e);
      const value = e.target.value;

      if (debounceRef.current) clearTimeout(debounceRef.current);

      if (value.trim().length >= 10) {
        debounceRef.current = setTimeout(() => {
          runClassify(value);
        }, 1500);
      }
    },
    [handleChange, runClassify]
  );

  // ── Description blur — immediate classify ───────────────────────────

  const handleDescriptionBlur = useCallback(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    runClassify(form.description);
  }, [form.description, runClassify]);

  // ── Submit ──────────────────────────────────────────────────────────

  const handleSubmit = useCallback(
    async (e) => {
      e.preventDefault();

      if (!form.title.trim() || !form.description.trim()) {
        setErrorMsg("Title and description are required.");
        return;
      }

      setSubmitting(true);
      setErrorMsg("");
      setSuccessMsg("");

      try {
        await createTicket(form);
        setForm(INITIAL_FORM);
        setSuccessMsg("Ticket created successfully!");
        if (onTicketCreated) onTicketCreated();
      } catch (err) {
        const detail =
          err.response?.data?.detail ||
          Object.values(err.response?.data || {})
            .flat()
            .join(" ") ||
          "Failed to create ticket.";
        setErrorMsg(detail);
      } finally {
        setSubmitting(false);
      }
    },
    [form, onTicketCreated]
  );

  return (
    <form className="ticket-form" onSubmit={handleSubmit}>
      {/* Title */}
      <div className="form-group">
        <label htmlFor="title">Title</label>
        <input
          id="title"
          name="title"
          type="text"
          maxLength={200}
          required
          placeholder="Brief summary of your issue"
          value={form.title}
          onChange={handleChange}
        />
        <span className="char-count">{form.title.length}/200</span>
      </div>

      {/* Description */}
      <div className="form-group">
        <label htmlFor="description">Description</label>
        <textarea
          id="description"
          name="description"
          required
          rows={5}
          placeholder="Describe your issue in detail..."
          value={form.description}
          onChange={handleDescriptionChange}
          onBlur={handleDescriptionBlur}
        />
        {classifying && (
          <span className="classify-indicator">
            🤖 AI is analyzing your description...
          </span>
        )}
      </div>

      {/* Category & Priority side-by-side */}
      <div className="form-row">
        <div className="form-group">
          <label htmlFor="category">
            Category
            {classifying && <span className="ai-badge">AI suggesting...</span>}
          </label>
          <select
            id="category"
            name="category"
            value={form.category}
            onChange={handleChange}
          >
            {CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat.charAt(0).toUpperCase() + cat.slice(1)}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="priority">
            Priority
            {classifying && <span className="ai-badge">AI suggesting...</span>}
          </label>
          <select
            id="priority"
            name="priority"
            value={form.priority}
            onChange={handleChange}
          >
            {PRIORITIES.map((pri) => (
              <option key={pri} value={pri}>
                {pri.charAt(0).toUpperCase() + pri.slice(1)}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Messages */}
      {successMsg && <div className="msg msg--success">{successMsg}</div>}
      {errorMsg && <div className="msg msg--error">{errorMsg}</div>}

      {/* Submit */}
      <button type="submit" className="btn btn--primary" disabled={submitting}>
        {submitting ? "Submitting..." : "Submit Ticket"}
      </button>
    </form>
  );
}

export default TicketForm;
