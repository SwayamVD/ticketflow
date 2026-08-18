import React, { useState } from "react";
import { Routes, Route, NavLink } from "react-router-dom";
import SubmitTicket from "./pages/SubmitTicket.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import TicketView from "./pages/TicketView.jsx";

const navLinkClass = ({ isActive }) =>
  `px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
    isActive
      ? "bg-accent-teal text-white"
      : "text-dark-text-muted hover:text-dark-text"
  }`;

export default function App() {
  const [userRole, setUserRole] = useState("normal_user");

  return (
    <div className="min-h-screen flex flex-col bg-dark-bg text-dark-text">
      {/* Header */}
      <header className="bg-dark-surface border-b border-dark-border sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <svg
              className="w-6 h-6 text-accent-teal"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.5"
            >
              <rect x="3" y="5" width="18" height="14" rx="2" />
              <line x1="3" y1="10" x2="21" y2="10" />
              <circle cx="8" cy="17.5" r="1" fill="currentColor" />
            </svg>
            <span className="font-bold text-dark-text text-lg">
              ConfiTicketAI
            </span>
          </div>
          <div className="flex items-center gap-6">
            <nav className="flex items-center gap-2">
              <NavLink to="/" end className={navLinkClass}>
                Submit Ticket
              </NavLink>
              {userRole === "support_engineer" && (
                <NavLink to="/dashboard" className={navLinkClass}>
                  Dashboard
                </NavLink>
              )}
            </nav>
            {/* User role selector */}
            <select
              value={userRole}
              onChange={(e) => setUserRole(e.target.value)}
              className="px-3 py-2 rounded-lg text-sm font-medium bg-dark-surface border border-dark-border text-dark-text cursor-pointer hover:border-accent-teal transition-colors"
            >
              <option value="normal_user">Normal User</option>
              <option value="support_engineer">Support Engineer</option>
            </select>
          </div>
        </div>
      </header>

      {/* Main */}
      <main className="flex-1 max-w-6xl mx-auto w-full px-4 py-8">
        <Routes>
          <Route path="/" element={<SubmitTicket userRole={userRole} />} />
          <Route
            path="/dashboard"
            element={<Dashboard userRole={userRole} />}
          />
          <Route
            path="/tickets/:ticketId"
            element={<TicketView userRole={userRole} />}
          />
        </Routes>
      </main>

      {/* Footer */}
      <footer className="text-center py-4 text-xs text-dark-text-muted border-t border-dark-border">
        ConfiTicketAI · Powered by FastAPI + scikit-learn + ChromaDB
      </footer>
    </div>
  );
}
