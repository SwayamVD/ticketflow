export default function Spinner({ size = "md", className = "" }) {
  const sz =
    { sm: "w-4 h-4", md: "w-5 h-5", lg: "w-7 h-7", xl: "w-10 h-10" }[size] ??
    "w-5 h-5";
  return (
    <svg
      className={`animate-spin-slow text-accent ${sz} ${className}`}
      viewBox="0 0 24 24"
      fill="none"
    >
      <circle
        cx="12"
        cy="12"
        r="10"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeOpacity="0.15"
      />
      <path
        d="M12 2a10 10 0 0 1 10 10"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeLinecap="round"
      />
    </svg>
  );
}
