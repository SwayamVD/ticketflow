import React, { useState } from "react";
import toast from "react-hot-toast";
import { ticketsAPI } from "../services/api.js";
import {
  IconZap,
  IconRefresh,
  IconChevronUp,
  IconChevronDown,
  IconCopy,
  IconLoader,
  IconShield,
  IconFilter,
  IconCheck,
  IconAlertTriangle,
} from "../utils/icons.jsx";

// ── Helpers ────────────────────────────────────────────────────────────────

const StatusPill = ({ status }) => {
  const map = {
    ok: "bg-[#2a4a3d] text-[#a0e7e5]",
    error: "bg-[#4a2a2a] text-[#ff8888]",
    parse_error: "bg-[#4a4030] text-[#ffc75c]",
  };
  return (
    <span
      className={`text-xs font-medium px-2.5 py-0.5 rounded-full ${map[status] ?? "bg-[#2a2a2a] text-[#888888]"}`}
    >
      {status}
    </span>
  );
};

const ThreatLevelBadge = ({ level }) => {
  const map = {
    none: "bg-[#2a4a3d] text-[#a0e7e5]",
    low: "bg-[#4a4030] text-[#ffc75c]",
    medium: "bg-[#4a3a2a] text-[#ffb366]",
    high: "bg-[#4a2a2a] text-[#ff8888]",
    critical: "bg-[#5a2a2a] text-[#ff6666] font-bold",
  };
  return (
    <span
      className={`text-xs font-semibold px-2.5 py-1 rounded-full uppercase tracking-wide ${map[level] ?? "bg-[#2a2a2a] text-[#888888]"}`}
    >
      {level}
    </span>
  );
};

// ── Agent panels ──────────────────────────────────────────────────────────

function ResponseAgentPanel({ data }) {
  const [copied, setCopied] = useState(false);

  const copy = () => {
    navigator.clipboard.writeText(data.response ?? "");
    setCopied(true);
    toast.success("Response copied");
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <IconFilter className="w-5 h-5 text-accent-teal" />
        <h4 className="font-semibold text-dark-text">
          Agent 1 — Response Generator
        </h4>
        <StatusPill status={data.status} />
      </div>

      {data.status === "ok" && data.response ? (
        <div className="bg-dark-surface border border-dark-border rounded-lg p-4">
          <pre className="text-sm text-dark-text whitespace-pre-wrap font-sans leading-relaxed">
            {data.response}
          </pre>
          <button
            onClick={copy}
            className="mt-3 text-xs text-accent-teal hover:text-accent-teal-light font-medium flex items-center gap-1.5 transition"
          >
            <IconCopy className="w-4 h-4" />
            {copied ? "Copied" : "Copy response"}
          </button>
        </div>
      ) : (
        <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3">
          <p className="text-sm text-[#ff8888]">
            Response generation failed — Ollama may be offline.
          </p>
        </div>
      )}
    </div>
  );
}

function SentimentPanel({ data }) {
  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <IconFilter className="w-5 h-5 text-accent-teal" />
        <h4 className="font-semibold text-dark-text">
          Agent 4 — Sentiment Analysis
        </h4>
        <StatusPill status={data.status} />
      </div>

      {data.status === "ok" ? (
        <div className="bg-dark-surface border border-dark-border rounded-lg p-4 space-y-3">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Sentiment
              </p>
              <p className="text-sm font-semibold text-dark-text">
                {data.sentiment_level}
              </p>
            </div>
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Frustration Score
              </p>
              <p className="text-sm font-semibold text-dark-text">
                {(data.frustration_score * 100).toFixed(0)}%
              </p>
            </div>
          </div>
          {data.detected_emotions?.length > 0 && (
            <div>
              <p className="text-xs text-dark-text-muted mb-2 font-medium uppercase">
                Detected Emotions
              </p>
              <div className="flex flex-wrap gap-1.5">
                {data.detected_emotions.map((emotion, i) => (
                  <span
                    key={i}
                    className="text-xs bg-dark-hover text-dark-text-muted px-2 py-0.5 rounded"
                  >
                    {emotion}
                  </span>
                ))}
              </div>
            </div>
          )}
          {data.recommendation && (
            <div className="pt-2 border-t border-dark-border">
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Recommendation
              </p>
              <p className="text-sm text-dark-text">{data.recommendation}</p>
            </div>
          )}
        </div>
      ) : (
        <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3">
          <p className="text-sm text-[#ff8888]">
            Sentiment analysis unavailable
          </p>
        </div>
      )}
    </div>
  );
}

function PriorityPredictPanel({ data }) {
  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <IconFilter className="w-5 h-5 text-accent-teal" />
        <h4 className="font-semibold text-dark-text">
          Agent 5 — Priority Prediction
        </h4>
        <StatusPill status={data.status} />
      </div>

      {data.status === "ok" ? (
        <div className="bg-dark-surface border border-dark-border rounded-lg p-4 space-y-3">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Predicted Priority
              </p>
              <p className="text-sm font-semibold text-dark-text">
                {data.predicted_priority}
              </p>
            </div>
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Confidence
              </p>
              <p className="text-sm font-semibold text-dark-text">
                {(data.confidence * 100).toFixed(0)}%
              </p>
            </div>
          </div>
          {data.urgency_signals?.length > 0 && (
            <div>
              <p className="text-xs text-dark-text-muted mb-2 font-medium uppercase">
                Urgency Signals
              </p>
              <div className="flex flex-wrap gap-1.5">
                {data.urgency_signals.map((signal, i) => (
                  <span
                    key={i}
                    className="text-xs bg-[#4a3a2a] text-[#ffb366] px-2 py-0.5 rounded"
                  >
                    {signal}
                  </span>
                ))}
              </div>
            </div>
          )}
          {data.recommendation && (
            <div className="pt-2 border-t border-dark-border">
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Recommendation
              </p>
              <p className="text-sm text-dark-text">{data.recommendation}</p>
            </div>
          )}
        </div>
      ) : (
        <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3">
          <p className="text-sm text-[#ff8888]">
            Priority prediction unavailable
          </p>
        </div>
      )}
    </div>
  );
}

function SLADeadlinePanel({ data }) {
  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <IconFilter className="w-5 h-5 text-accent-teal" />
        <h4 className="font-semibold text-dark-text">
          Agent 6 — SLA Deadline Prediction
        </h4>
        <StatusPill status={data.status} />
      </div>

      {data.status === "ok" ? (
        <div className="bg-dark-surface border border-dark-border rounded-lg p-4 space-y-3">
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Response Deadline
              </p>
              <p className="text-sm font-semibold text-dark-text">
                {data.response_deadline_hours.toFixed(1)} hours
              </p>
            </div>
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Resolution Deadline
              </p>
              <p className="text-sm font-semibold text-dark-text">
                {data.resolution_deadline_hours.toFixed(1)} hours
              </p>
            </div>
          </div>
          {data.adjusted_for_category && (
            <div className="pt-2 border-t border-dark-border">
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Category Adjustment
              </p>
              <p className="text-sm text-dark-text">
                {data.adjusted_for_category}
              </p>
            </div>
          )}
          {data.escalation_rule && (
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase">
                Escalation Rule
              </p>
              <p className="text-sm text-dark-text">{data.escalation_rule}</p>
            </div>
          )}
        </div>
      ) : (
        <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3">
          <p className="text-sm text-[#ff8888]">
            SLA deadline prediction unavailable
          </p>
        </div>
      )}
    </div>
  );
}

function SecurityAgentPanel({ data }) {
  const isClean = !data.threat_detected;
  const bgColor = isClean
    ? "bg-[#2a4a3d] border-[#3a6a5a]"
    : "bg-[#4a2a2a] border-[#6a3a3a]";
  const icon = isClean ? IconCheck : IconAlertTriangle;
  const Icon = icon;

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <IconShield className="w-5 h-5 text-accent-teal" />
        <h4 className="font-semibold text-dark-text">
          Agent 2 — Security Threat Detector
        </h4>
        <StatusPill status={data.status} />
        <span className="ml-auto text-xs text-dark-text-muted font-mono">
          {data.model}
        </span>
      </div>

      {data.status !== "error" ? (
        <div className={`border rounded-lg p-4 space-y-3 ${bgColor}`}>
          {/* Threat summary row */}
          <div className="flex flex-wrap items-center gap-3">
            <Icon
              className="w-5 h-5"
              style={{ color: isClean ? "#a0e7e5" : "#ff8888" }}
            />
            <span className="text-sm font-medium text-dark-text">
              {data.threat_detected ? "Threat Detected" : "No Threats Found"}
            </span>
            <ThreatLevelBadge level={data.threat_level ?? "none"} />
            <span
              className={`text-xs font-medium px-2.5 py-0.5 rounded-full ${
                data.safe_to_proceed
                  ? "bg-[#2a4a3d] text-[#a0e7e5]"
                  : "bg-[#4a2a2a] text-[#ff8888]"
              }`}
            >
              {data.safe_to_proceed ? "Safe" : "Blocked"}
            </span>
          </div>

          {/* Threat types */}
          {data.threat_types?.length > 0 && (
            <div>
              <p className="text-xs text-dark-text-muted mb-2 font-medium uppercase tracking-wide">
                Threat Types
              </p>
              <div className="flex flex-wrap gap-1.5">
                {data.threat_types.map((t, i) => (
                  <span
                    key={i}
                    className="text-xs bg-[#4a2a2a] text-[#ff8888] px-2 py-0.5 rounded border border-[#6a3a3a]"
                  >
                    {t}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Indicators */}
          {data.indicators?.length > 0 && (
            <div>
              <p className="text-xs text-dark-text-muted mb-2 font-medium uppercase tracking-wide">
                Indicators Found
              </p>
              <ul className="space-y-1">
                {data.indicators.map((ind, i) => (
                  <li
                    key={i}
                    className="text-xs text-dark-text-muted flex gap-2"
                  >
                    <span className="text-[#ff8888] shrink-0">→</span>
                    <code className="text-[#a0e7e5] bg-dark-surface px-1 py-0.5 rounded text-xs">
                      "{ind}"
                    </code>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Recommendation */}
          {data.recommendation && (
            <div className="pt-2 border-t border-dark-border">
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase tracking-wide">
                Recommendation
              </p>
              <p className="text-sm text-dark-text">{data.recommendation}</p>
            </div>
          )}
        </div>
      ) : (
        <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3">
          <p className="text-sm text-[#ff8888]">
            Security check unavailable — Ollama may be offline.
          </p>
          {data.error && (
            <p className="text-xs text-[#ff6666] mt-1 font-mono">
              {data.error}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

function ClassifierAgentPanel({ data }) {
  const categoryColors = {
    Network: "bg-[#2a3a4a] text-[#88bfff]",
    Auth: "bg-[#2a4a3d] text-[#a0e7e5]",
    Software: "bg-[#3a2a4a] text-[#b088ff]",
    Hardware: "bg-[#4a3a2a] text-[#ffb366]",
    Access: "bg-[#2a4a3d] text-[#a0e7e5]",
    Billing: "bg-[#4a2a3a] text-[#ff88b3]",
    Email: "bg-[#4a4a2a] text-[#ffc75c]",
    Security: "bg-[#4a2a2a] text-[#ff8888]",
    ServiceRequest: "bg-[#2a4a2a] text-[#88ff88]",
    Database: "bg-[#2a3a4a] text-[#88bfff]",
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center gap-2">
        <IconFilter className="w-5 h-5 text-accent-teal" />
        <h4 className="font-semibold text-dark-text">
          Agent 3 — Zero-Shot Classifier
        </h4>
        <StatusPill status={data.status} />
      </div>

      {data.status === "ok" ? (
        <div className="bg-dark-surface border border-dark-border rounded-lg p-4 space-y-3">
          {/* Category */}
          <div>
            <p className="text-xs text-dark-text-muted mb-2 font-medium uppercase tracking-wide">
              Category Classification
            </p>
            <div className="flex items-center gap-3">
              <span
                className={`text-sm font-semibold px-3 py-1 rounded ${categoryColors[data.category] ?? "bg-dark-border text-dark-text-muted"}`}
              >
                {data.category}
              </span>
              <span className="text-xs text-dark-text-muted">
                {data.category_confidence != null
                  ? `${(data.category_confidence * 100).toFixed(0)}% confidence`
                  : ""}
              </span>
            </div>
          </div>

          {/* Keywords Found */}
          {data.keywords_found?.length > 0 && (
            <div>
              <p className="text-xs text-dark-text-muted mb-2 font-medium uppercase tracking-wide">
                Keywords Found
              </p>
              <div className="flex flex-wrap gap-1.5">
                {data.keywords_found.map((kw, i) => (
                  <span
                    key={i}
                    className="text-xs bg-dark-hover text-dark-text-muted px-2 py-0.5 rounded border border-dark-border"
                  >
                    "{kw}"
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Reasoning */}
          {data.reasoning && (
            <div>
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase tracking-wide">
                Classification Reasoning
              </p>
              <p className="text-sm text-dark-text italic">{data.reasoning}</p>
            </div>
          )}

          {/* Alternative Category */}
          {data.alternative_category && (
            <div className="pt-2 border-t border-dark-border">
              <p className="text-xs text-dark-text-muted mb-1 font-medium uppercase tracking-wide">
                Alternative Category
              </p>
              <p className="text-sm text-dark-text">
                {data.alternative_category}
              </p>
            </div>
          )}
        </div>
      ) : (
        <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3">
          <p className="text-sm text-[#ff8888]">
            Classification unavailable — Ollama may be offline.
          </p>
          {data.error && (
            <p className="text-xs text-[#ff6666] mt-1 font-mono">
              {data.error}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

// ── Main export ──────────────────────────────────────────────────────────────

/**
 * OllamaAnalysis — shows all 6 Ollama agent results.
 *
 * Permission: Only Support Engineers can use this feature.
 * Normal Users will see a permission denied message.
 *
 * Props:
 *   ticketId      — used when re-running agents on demand
 *   analysis      — initial ollama_analysis object from the ticket (may be null)
 *   userRole      — user role (normal_user | support_engineer)
 */
export default function OllamaAnalysis({
  ticketId,
  analysis: initialAnalysis,
  userRole = "normal_user",
}) {
  const [analysis, setAnalysis] = useState(initialAnalysis);
  const [running, setRunning] = useState(false);
  const [open, setOpen] = useState(!!initialAnalysis?.agents_available);

  const rerun = async () => {
    setRunning(true);
    try {
      const res = await ticketsAPI.runAiAnalysis(ticketId, userRole);
      setAnalysis(res.data.ollama_analysis);
      setOpen(true);
      toast.success("AI analysis refreshed");
    } catch (err) {
      toast.error("Failed to run AI analysis — is Ollama running?");
      console.error(err);
    } finally {
      setRunning(false);
    }
  };

  const allErrored = analysis && !analysis.agents_available;

  // Permission check: Only Support Engineers can access Ollama agents
  if (userRole === "normal_user") {
    return (
      <div className="card-dark overflow-hidden">
        <div className="px-5 py-4 bg-dark-surface border-b border-dark-border">
          <h3 className="font-semibold text-dark-text flex items-center gap-2">
            <IconZap className="w-5 h-5 text-accent-teal" />
            Ollama AI Analysis
          </h3>
        </div>
        <div className="px-5 py-6 text-center">
          <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-4">
            <p className="text-sm text-[#ff8888] font-medium">
              ⛔ Access Denied
            </p>
            <p className="text-xs text-dark-text-muted mt-2">
              Only Support Engineers can access AI analysis features.
            </p>
          </div>
        </div>
      </div>
    );
  }

  // Support Engineer access
  return (
    <div className="card-dark overflow-hidden">
      {/* Header */}
      <div className="flex items-center gap-2 px-5 py-3 bg-dark-surface border-b border-dark-border">
        <IconZap className="w-5 h-5 text-accent-teal" />
        <h3 className="font-semibold text-dark-text flex-1">
          Ollama AI Analysis (6 Agents)
        </h3>

        {analysis?.ollama_model && (
          <span className="text-xs text-dark-text-muted font-mono bg-dark-hover px-2.5 py-0.5 rounded border border-dark-border">
            {analysis.ollama_model}
          </span>
        )}

        {/* Re-run button */}
        <button
          onClick={rerun}
          disabled={running}
          className="text-xs text-accent-teal border border-[#3a6a5a] px-3 py-1.5 rounded-lg hover:bg-dark-hover disabled:opacity-50 transition-colors font-medium flex items-center gap-1.5"
        >
          <IconRefresh className="w-4 h-4" />
          {running ? "Running…" : "Re-run"}
        </button>

        {/* Collapse toggle */}
        {analysis && (
          <button
            onClick={() => setOpen(!open)}
            className="text-dark-text-muted hover:text-dark-text"
          >
            {open ? (
              <IconChevronUp className="w-5 h-5" />
            ) : (
              <IconChevronDown className="w-5 h-5" />
            )}
          </button>
        )}
      </div>

      {/* Body */}
      {!analysis && !running && (
        <div className="px-5 py-6 text-center">
          <p className="text-sm text-dark-text-muted mb-4">
            AI analysis was not run — Ollama may have been offline when this
            ticket was created.
          </p>
          <button
            onClick={rerun}
            disabled={running}
            className="btn-primary inline-flex items-center gap-2"
          >
            <IconZap className="w-4 h-4" />
            {running ? "Running agents…" : "Run AI Analysis Now"}
          </button>
        </div>
      )}

      {running && (
        <div className="px-5 py-8 text-center">
          <div className="inline-flex items-center gap-3 text-accent-teal">
            <IconLoader className="w-5 h-5 animate-spin" />
            <span className="text-sm font-medium">
              Running 6 agents in parallel…
            </span>
          </div>
          <p className="text-xs text-dark-text-muted mt-2">
            This may take 10–30 seconds depending on your hardware.
          </p>
        </div>
      )}

      {analysis && open && !running && (
        <div className="px-5 py-5 space-y-6 divide-y divide-dark-border">
          {allErrored && (
            <div className="bg-[#4a2a2a] border border-[#6a3a3a] rounded-lg p-3 mb-2">
              <p className="text-sm text-[#ff8888]">
                All agents failed. Make sure Ollama is running:
                <code className="ml-2 bg-dark-surface px-2 py-0.5 rounded text-xs text-[#a0e7e5]">
                  ollama serve
                </code>
              </p>
            </div>
          )}

          {/* Agent Results */}
          <div className="pt-0">
            <ResponseAgentPanel data={analysis.response_agent} />
          </div>
          <div className="pt-5">
            <SecurityAgentPanel data={analysis.security_agent} />
          </div>
          <div className="pt-5">
            <ClassifierAgentPanel data={analysis.classifier_agent} />
          </div>
          <div className="pt-5">
            <SentimentPanel data={analysis.sentiment_agent} />
          </div>
          <div className="pt-5">
            <PriorityPredictPanel data={analysis.priority_agent} />
          </div>
          <div className="pt-5">
            <SLADeadlinePanel data={analysis.sla_agent} />
          </div>
        </div>
      )}
    </div>
  );
}
