/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["DM Sans", "sans-serif"],
      },
      colors: {
        // Base surfaces
        bg: "#0d0d0f",
        surface: "#131317",
        "surface-2": "#1a1a20",
        "surface-3": "#212128",
        border: "#2a2a35",
        "border-subtle": "#1e1e26",

        // Text
        text: "#f0f0f4",
        "text-muted": "#8888a0",
        "text-faint": "#555566",

        // Accent — indigo-violet
        accent: {
          DEFAULT: "#7c6fcd",
          hover: "#9585e0",
          subtle: "#7c6fcd1a",
          border: "#7c6fcd40",
        },

        // Status colours
        success: { DEFAULT: "#22c55e", subtle: "#22c55e18", border: "#22c55e35" },
        warning: { DEFAULT: "#f59e0b", subtle: "#f59e0b18", border: "#f59e0b35" },
        danger:  { DEFAULT: "#ef4444", subtle: "#ef444418", border: "#ef444435" },
        info:    { DEFAULT: "#38bdf8", subtle: "#38bdf818", border: "#38bdf835" },

        // Priority colours
        critical: { DEFAULT: "#ef4444", subtle: "#ef444415" },
        high:     { DEFAULT: "#f97316", subtle: "#f9731615" },
        medium:   { DEFAULT: "#f59e0b", subtle: "#f59e0b15" },
        low:      { DEFAULT: "#22c55e", subtle: "#22c55e15" },
      },
      borderRadius: {
        xl: "0.875rem",
        "2xl": "1.125rem",
      },
      boxShadow: {
        card: "0 1px 3px rgba(0,0,0,0.5), 0 0 0 1px rgba(255,255,255,0.03)",
        glow: "0 0 20px rgba(124,111,205,0.2)",
      },
      animation: {
        "fade-in": "fadeIn 0.2s ease-out",
        "slide-up": "slideUp 0.25s ease-out",
        "spin-slow": "spin 1.4s linear infinite",
      },
      keyframes: {
        fadeIn: { from: { opacity: 0 }, to: { opacity: 1 } },
        slideUp: { from: { opacity: 0, transform: "translateY(8px)" }, to: { opacity: 1, transform: "translateY(0)" } },
      },
    },
  },
  plugins: [],
};
