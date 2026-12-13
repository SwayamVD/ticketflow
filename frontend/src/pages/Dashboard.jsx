import { useState, useEffect, useCallback } from "react";
import toast from "react-hot-toast";
import StatsGrid from "../components/dashboard/StatsGrid";
import DistributionChart from "../components/dashboard/DistributionChart";
import TicketTable from "../components/dashboard/TicketTable";
import Spinner from "../components/ui/Spinner";
import { listTickets, getAnalytics } from "../api/tickets";

export default function Dashboard() {
  const [analytics, setAnalytics] = useState(null);
  const [tickets, setTickets] = useState([]);
  const [filters, setFilters] = useState({});
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(
    async (silent = false) => {
      if (!silent) setLoading(true);
      else setRefreshing(true);
      try {
        const [analyticsResult, ticketsResult] = await Promise.allSettled([
          getAnalytics(),
          listTickets(filters),
        ]);

        if (analyticsResult.status === "fulfilled") {
          setAnalytics(analyticsResult.value);
        } else {
          console.error("Analytics failed:", analyticsResult.reason);
          toast.error("Could not load analytics stats.");
        }

        if (ticketsResult.status === "fulfilled") {
          setTickets(ticketsResult.value);
        } else {
          const msg =
            ticketsResult.reason?.response?.data?.detail ??
            "Failed to load tickets.";
          toast.error(
            typeof msg === "string" ? msg : "Failed to load tickets.",
          );
        }
      } catch (err) {
        toast.error("Failed to load dashboard data.");
      } finally {
        setLoading(false);
        setRefreshing(false);
      }
    },
    [filters],
  );

  useEffect(() => {
    load();
  }, [load]);

  function handleFilterChange(patch) {
    setFilters((prev) => ({ ...prev, ...patch }));
  }

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-24 gap-3">
        <Spinner size="xl" />
        <p className="text-sm text-text-muted">Loading dashboard…</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      {/* Header */}
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight">Dashboard</h1>
          <p className="text-sm text-text-muted mt-1">
            Overview of all tickets and system analytics.
          </p>
        </div>
        <button
          className="btn-secondary"
          onClick={() => load(true)}
          disabled={refreshing}
        >
          {refreshing ? (
            <Spinner size="sm" />
          ) : (
            <svg
              className="w-4 h-4"
              viewBox="0 0 16 16"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.5"
            >
              <path d="M13.5 8A5.5 5.5 0 1 1 8 2.5" strokeLinecap="round" />
              <path
                d="M8 1v3.5H4.5"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          )}
          Refresh
        </button>
      </div>

      {/* Stats */}
      <StatsGrid analytics={analytics} />

      {/* Distribution charts */}
      <DistributionChart analytics={analytics} />

      {/* Ticket table */}
      <TicketTable
        tickets={tickets}
        filters={filters}
        onFilterChange={handleFilterChange}
      />
    </div>
  );
}
