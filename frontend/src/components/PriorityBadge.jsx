import React from "react";

const COLORS = {
  Critical: "bg-[#4a2a2a] text-[#ff8888] border border-[#6a3a3a]",
  High: "bg-[#4a3a2a] text-[#ffb366] border border-[#6a4a2a]",
  Medium: "bg-[#4a4a2a] text-[#ffd466] border border-[#6a6a2a]",
  Low: "bg-[#2a4a3d] text-[#88ff88] border border-[#3a6a5a]",
};

export default function PriorityBadge({ priority }) {
  return (
    <span
      className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${COLORS[priority] ?? "bg-[#2a2a2a] text-[#888888]"}`}
    >
      {priority}
    </span>
  );
}
