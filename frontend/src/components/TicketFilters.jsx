import React from "react";

const CATEGORIES = ["", "billing", "technical", "account", "general"];
const PRIORITIES = ["", "low", "medium", "high", "critical"];
const STATUSES = ["", "open", "in_progress", "resolved", "closed"];

/**
 * Filter controls — dropdowns for category, priority, status and a
 * text search input. All state is controlled by the parent component.
 */
function TicketFilters({ filters, onFilterChange }) {
  const handleChange = (e) => {
    const { name, value } = e.target;
    onFilterChange({ ...filters, [name]: value });
  };

  const formatLabel = (s) =>
    s ? s.replace("_", " ").replace(/\b\w/g, (c) => c.toUpperCase()) : "All";

  return (
    <div className="ticket-filters">
      <div className="filter-group">
        <label htmlFor="filter-search">Search</label>
        <input
          id="filter-search"
          name="search"
          type="text"
          placeholder="Search title & description..."
          value={filters.search}
          onChange={handleChange}
        />
      </div>

      <div className="filter-group">
        <label htmlFor="filter-category">Category</label>
        <select
          id="filter-category"
          name="category"
          value={filters.category}
          onChange={handleChange}
        >
          {CATEGORIES.map((cat) => (
            <option key={cat} value={cat}>
              {formatLabel(cat)}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="filter-priority">Priority</label>
        <select
          id="filter-priority"
          name="priority"
          value={filters.priority}
          onChange={handleChange}
        >
          {PRIORITIES.map((pri) => (
            <option key={pri} value={pri}>
              {formatLabel(pri)}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="filter-status">Status</label>
        <select
          id="filter-status"
          name="status"
          value={filters.status}
          onChange={handleChange}
        >
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {formatLabel(s)}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}

export default TicketFilters;
