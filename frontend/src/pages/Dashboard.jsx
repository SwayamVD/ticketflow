import React from "react";
import Analytics from "../components/Analytics.jsx";
import TicketList from "../components/TicketList.jsx";

export default function Dashboard({ userRole }) {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold text-dark-text mb-1">
          Ticket Dashboard
        </h1>
        <p className="text-dark-text-muted text-sm">
          Monitor and manage all support tickets
        </p>
      </div>

      <Analytics userRole={userRole} />

      <div>
        <h2 className="text-lg font-semibold text-dark-text mb-3">
          All Tickets
        </h2>
        <TicketList userRole={userRole} />
      </div>
    </div>
  );
}
