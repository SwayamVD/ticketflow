import React from "react";

const COLORS = {
  open: "bg-[#2a3a4a] text-[#88bfff]",
  in_progress: "bg-[#3a3a2a] text-[#ffc75c]",
  resolved: "bg-[#2a4a3d] text-[#a0e7e5]",
  closed: "bg-[#3a2a2a] text-[#888888]",
};

export default function StatusBadge({ status }) {
  return (
    <span
      className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium ${COLORS[status] ?? "bg-[#2a2a2a] text-[#888888]"}`}
    >
      {status.replace("_", " ")}
    </span>
  );
}
