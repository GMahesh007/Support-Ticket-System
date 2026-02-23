/**
 * Centralized API service for all ticket-related HTTP calls.
 *
 * Uses a shared Axios instance for consistent base URL, headers, timeouts,
 * and error logging. All API calls are exported as named functions.
 */
import axios from "axios";

const api = axios.create({
  baseURL: "/api/tickets",
  headers: { "Content-Type": "application/json" },
  timeout: 30000,
});

// ── Response error interceptor ──────────────────────────────────────────

api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error(
      "[API Error]",
      error.response?.status,
      error.response?.data || error.message
    );
    return Promise.reject(error);
  }
);

// ── Ticket CRUD ─────────────────────────────────────────────────────────

/**
 * Fetch all tickets with optional query parameters.
 * @param {Object} params - { category, priority, status, search }
 */
export const getTickets = async (params = {}) => {
  const response = await api.get("/", { params });
  return response.data;
};

/**
 * Create a new ticket.
 * @param {Object} data - { title, description, category, priority }
 */
export const createTicket = async (data) => {
  const response = await api.post("/", data);
  return response.data;
};

/**
 * Partially update a ticket.
 * @param {number} id - Ticket ID
 * @param {Object} data - Fields to update (e.g., { status: "resolved" })
 */
export const updateTicket = async (id, data) => {
  const response = await api.patch(`/${id}/`, data);
  return response.data;
};

// ── Stats ───────────────────────────────────────────────────────────────

/** Fetch aggregated ticket statistics. */
export const getStats = async () => {
  const response = await api.get("/stats/");
  return response.data;
};

// ── LLM Classification ─────────────────────────────────────────────────

/**
 * Send a description to the LLM classify endpoint.
 * Returns { suggested_category, suggested_priority } on success.
 * Returns null on failure — caller handles gracefully.
 */
export const classifyTicket = async (description) => {
  try {
    const response = await api.post("/classify/", { description });
    return response.data;
  } catch (error) {
    console.warn(
      "[Classify] LLM classification failed — user will set manually.",
      error.message
    );
    return null;
  }
};
