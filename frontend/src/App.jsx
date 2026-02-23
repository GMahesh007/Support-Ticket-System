import React, { useState, useCallback } from "react";
import TicketForm from "./components/TicketForm";
import TicketList from "./components/TicketList";
import StatsDashboard from "./components/StatsDashboard";

/**
 * Root application component.
 *
 * Manages a refreshKey counter that increments on ticket creation or update.
 * Child components re-fetch data when refreshKey changes, avoiding full
 * page reloads while keeping all data in sync.
 */
function App() {
  const [refreshKey, setRefreshKey] = useState(0);

  const triggerRefresh = useCallback(() => {
    setRefreshKey((prev) => prev + 1);
  }, []);

  return (
    <div className="app-container">
      <header className="app-header">
        <h1>🎫 Support Ticket System</h1>
        <p className="app-subtitle">
          AI-powered ticket classification &amp; management
        </p>
      </header>

      <main className="app-main">
        <section className="app-section">
          <StatsDashboard refreshKey={refreshKey} />
        </section>

        <section className="app-section">
          <h2>Submit a Ticket</h2>
          <TicketForm onTicketCreated={triggerRefresh} />
        </section>

        <section className="app-section">
          <h2>All Tickets</h2>
          <TicketList
            refreshKey={refreshKey}
            onTicketUpdated={triggerRefresh}
          />
        </section>
      </main>
    </div>
  );
}

export default App;
