import { NavLink } from "react-router-dom";

const link = ({ isActive }) =>
  `px-3 py-1.5 rounded-lg text-sm font-medium transition-colors duration-150 ${
    isActive
      ? "bg-accent-subtle text-accent border border-accent-border"
      : "text-text-muted hover:text-text hover:bg-surface-2"
  }`;

export default function Navbar() {
  return (
    <header className="sticky top-0 z-30 bg-bg/80 backdrop-blur-md border-b border-border-subtle">
      <div className="max-w-6xl mx-auto px-5 h-14 flex items-center justify-between gap-6">
        {/* Logo */}
        <NavLink to="/" className="flex items-center gap-2.5 group">
          <div className="w-7 h-7 rounded-lg bg-accent flex items-center justify-center shadow-glow">
            <svg
              className="w-4 h-4 text-white"
              viewBox="0 0 16 16"
              fill="currentColor"
            >
              <path d="M2 3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v2H2V3ZM2 7h12v6a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V7Zm4 2a.75.75 0 0 0 0 1.5h4a.75.75 0 0 0 0-1.5H6Z" />
            </svg>
          </div>
          <span className="font-semibold text-text tracking-tight">
            TicketFlow
          </span>
        </NavLink>

        {/* Nav */}
        <nav className="flex items-center gap-1">
          <NavLink to="/" end className={link}>
            Submit
          </NavLink>
          <NavLink to="/dashboard" className={link}>
            Dashboard
          </NavLink>
        </nav>
      </div>
    </header>
  );
}
