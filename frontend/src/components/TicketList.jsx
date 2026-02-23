import React, { useEffect, useState, useCallback } from "react";
import { getTickets, updateTicket } from "../api/ticketService";
import TicketFilters from "./TicketFilters";

const STATUS_OPTIONS = ["open", "in_progress", "resolved", "closed"];

const INITIAL_FILTERS = {
  search: "",
  category: "",
  priority: "",
  status: "",
};

/**
 * Filterable, searchable list of all tickets (newest first).
 *
 * Features:
 *  - Category / priority / status filter dropdowns
 *  - Text search across title & description
 *  - Inline status change via dropdown (PATCH)
 *  - Auto-refetches when refreshKey changes
 *  - 400ms debounce on filter/search changes to limit API calls
 */
function TicketList({ refreshKey, onTicketUpdated }) {
  const [tickets, setTickets] = useState([]);
  const [filters, setFilters] = useState(INITIAL_FILTERS);
  const [activeFilters, setActiveFilters] = useState(INITIAL_FILTERS);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [updatingId, setUpdatingId] = useState(null);

  // ── Fetch tickets with current active filters ───────────────────────

  const fetchTickets = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = Object.fromEntries(
        Object.entries(activeFilters).filter(([, v]) => v !== "")
      );
      const data = await getTickets(params);
      setTickets(data.results || []);
    } catch (err) {
      setError("Failed to load tickets.");
      console.error("[TicketList] Fetch error:", err);
    } finally {
      setLoading(false);
    }
  }, [activeFilters]);

  // Re-fetch when active filters or refreshKey changes
  useEffect(() => {
    fetchTickets();
  }, [fetchTickets, refreshKey]);

  // Debounce filter changes (400ms) before applying
  useEffect(() => {
    const timer = setTimeout(() => {
      setActiveFilters(filters);
    }, 400);
    return () => clearTimeout(timer);
  }, [filters]);

  const handleFilterChange = useCallback((newFilters) => {
    setFilters(newFilters);
  }, []);

  // ── Inline status update ────────────────────────────────────────────

  const handleStatusChange = useCallback(
    async (ticketId, newStatus) => {
      setUpdatingId(ticketId);
      try {
        await updateTicket(ticketId, { status: newStatus });
        setTickets((prev) =>
          prev.map((t) =>
            t.id === ticketId ? { ...t, status: newStatus } : t
          )
        );
        if (onTicketUpdated) onTicketUpdated();
      } catch (err) {
        console.error("[TicketList] Status update failed:", err);
      } finally {
        setUpdatingId(null);
      }
    },
    [onTicketUpdated]
  );

  // ── Helpers ─────────────────────────────────────────────────────────

  const truncate = (text, max = 120) =>
    text.length > max ? text.slice(0, max) + "…" : text;

  const formatDate = (iso) =>
    new Date(iso).toLocaleString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });

  const formatStatus = (s) =>
    s.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());

  // ── Render ──────────────────────────────────────────────────────────

  return (
    <div className="ticket-list-container">
      <TicketFilters filters={filters} onFilterChange={handleFilterChange} />

      {loading && <div className="loading">Loading tickets...</div>}
      {error && <div className="msg msg--error">{error}</div>}

      {!loading && !error && tickets.length === 0 && (
        <div className="empty-state">No tickets found.</div>
      )}

      {!loading && !error && tickets.length > 0 && (
        <div className="ticket-table-wrapper">
          <table className="ticket-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Description</th>
                <th>Category</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Created</th>
              </tr>
            </thead>
            <tbody>
              {tickets.map((ticket) => (
                <tr key={ticket.id}>
                  <td className="ticket-title">{ticket.title}</td>
                  <td className="ticket-desc">
                    {truncate(ticket.description)}
                  </td>
                  <td>
                    <span className={`badge badge--${ticket.category}`}>
                      {ticket.category}
                    </span>
                  </td>
                  <td>
                    <span className={`badge badge--${ticket.priority}`}>
                      {ticket.priority}
                    </span>
                  </td>
                  <td>
                    <select
                      className="status-select"
                      value={ticket.status}
                      disabled={updatingId === ticket.id}
                      onChange={(e) =>
                        handleStatusChange(ticket.id, e.target.value)
                      }
                    >
                      {STATUS_OPTIONS.map((s) => (
                        <option key={s} value={s}>
                          {formatStatus(s)}
                        </option>
                      ))}
                    </select>
                  </td>
                  <td className="ticket-date">
                    {formatDate(ticket.created_at)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default TicketList;
