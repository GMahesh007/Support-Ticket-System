import React, { useEffect, useState } from "react";
import { getStats } from "../api/ticketService";

/**
 * Displays aggregated ticket statistics fetched from GET /api/tickets/stats/.
 * Re-fetches whenever the refreshKey prop changes (e.g., after ticket creation).
 */
function StatsDashboard({ refreshKey }) {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    const fetchStats = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await getStats();
        if (!cancelled) setStats(data);
      } catch (err) {
        if (!cancelled) setError("Failed to load statistics.");
        console.error("[StatsDashboard] Fetch error:", err);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    fetchStats();
    return () => {
      cancelled = true;
    };
  }, [refreshKey]);

  if (loading) return <div className="stats-loading">Loading statistics...</div>;
  if (error) return <div className="stats-error">{error}</div>;
  if (!stats) return null;

  return (
    <div className="stats-dashboard">
      <h2>Dashboard</h2>

      {/* ── Summary cards ────────────────────────────────────────────── */}
      <div className="stats-cards">
        <div className="stat-card">
          <span className="stat-value">{stats.total_tickets}</span>
          <span className="stat-label">Total Tickets</span>
        </div>
        <div className="stat-card stat-card--open">
          <span className="stat-value">{stats.open_tickets}</span>
          <span className="stat-label">Open</span>
        </div>
        <div className="stat-card">
          <span className="stat-value">{stats.avg_tickets_per_day}</span>
          <span className="stat-label">Avg / Day</span>
        </div>
      </div>

      {/* ── Breakdowns ───────────────────────────────────────────────── */}
      <div className="stats-breakdowns">
        <div className="breakdown">
          <h3>Priority Breakdown</h3>
          <div className="breakdown-bars">
            {Object.entries(stats.priority_breakdown).map(([key, count]) => (
              <div key={key} className="breakdown-row">
                <span className={`badge badge--${key}`}>{key}</span>
                <div className="bar-track">
                  <div
                    className={`bar-fill bar-fill--${key}`}
                    style={{
                      width: stats.total_tickets
                        ? `${(count / stats.total_tickets) * 100}%`
                        : "0%",
                    }}
                  />
                </div>
                <span className="breakdown-count">{count}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="breakdown">
          <h3>Category Breakdown</h3>
          <div className="breakdown-bars">
            {Object.entries(stats.category_breakdown).map(([key, count]) => (
              <div key={key} className="breakdown-row">
                <span className={`badge badge--${key}`}>{key}</span>
                <div className="bar-track">
                  <div
                    className={`bar-fill bar-fill--${key}`}
                    style={{
                      width: stats.total_tickets
                        ? `${(count / stats.total_tickets) * 100}%`
                        : "0%",
                    }}
                  />
                </div>
                <span className="breakdown-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default StatsDashboard;
