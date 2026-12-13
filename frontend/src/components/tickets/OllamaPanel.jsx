import { useState } from "react";
import Spinner from "../ui/Spinner";
import Badge from "../ui/Badge";
import ProgressBar from "../ui/ProgressBar";
import { pct, priorityColor } from "../../utils/formatters";
import { runAiAnalysis } from "../../api/tickets";
import toast from "react-hot-toast";

function AgentSection({ title, children, status }) {
  const statusDot =
    status === "ok"
      ? "bg-success"
      : status === "error"
        ? "bg-danger"
        : "bg-text-faint";
  return (
    <div className="card-2 p-4 flex flex-col gap-3">
      <div className="flex items-center gap-2">
        <span className={`w-1.5 h-1.5 rounded-full ${statusDot}`} />
        <span className="text-xs font-semibold text-text-muted uppercase tracking-wider">
          {title}
        </span>
      </div>
      {children}
    </div>
  );
}

function KV({ label, value, mono }) {
  return (
    <div className="flex items-start gap-2">
      <span className="text-xs text-text-faint w-32 flex-shrink-0 pt-0.5">
        {label}
      </span>
      <span
        className={`text-sm flex-1 ${mono ? "font-mono text-xs" : "text-text-muted"}`}
      >
        {value ?? "—"}
      </span>
    </div>
  );
}

function Tags({ items = [] }) {
  if (!items.length)
    return <span className="text-xs text-text-faint">None detected</span>;
  return (
    <div className="flex flex-wrap gap-1">
      {items.map((t, i) => (
        <span
          key={i}
          className="px-2 py-0.5 rounded bg-surface-3 text-xs text-text-muted border border-border"
        >
          {t}
        </span>
      ))}
    </div>
  );
}

export default function OllamaPanel({ ticketId, existing }) {
  const [data, setData] = useState(existing ?? null);
  const [loading, setLoading] = useState(false);

  async function run() {
    setLoading(true);
    try {
      const res = await runAiAnalysis(ticketId);
      setData(res.ollama_analysis);
      toast.success("AI analysis complete");
    } catch (err) {
      const msg = err.response?.data?.detail ?? "Ollama may be offline.";
      toast.error(`Analysis failed: ${msg}`);
    } finally {
      setLoading(false);
    }
  }

  if (!data) {
    return (
      <div className="card p-5 flex flex-col items-center gap-3 text-center">
        <div className="w-10 h-10 rounded-full bg-accent-subtle border border-accent-border flex items-center justify-center">
          <svg
            className="w-5 h-5 text-accent"
            viewBox="0 0 20 20"
            fill="currentColor"
          >
            <path d="M10 2a8 8 0 1 0 0 16A8 8 0 0 0 10 2Zm0 3a1 1 0 1 1 0 2 1 1 0 0 1 0-2Zm1 9H9v-5h2v5Z" />
          </svg>
        </div>
        <div>
          <p className="text-sm font-medium text-text">AI Deep Analysis</p>
          <p className="text-xs text-text-faint mt-0.5">
            6 Ollama agents: Response · Security · Classifier · Sentiment ·
            Priority · SLA
          </p>
        </div>
        <button className="btn-primary" onClick={run} disabled={loading}>
          {loading ? (
            <>
              <Spinner size="sm" /> Running agents…
            </>
          ) : (
            "Run AI Analysis"
          )}
        </button>
      </div>
    );
  }

  const {
    response_agent,
    security_agent,
    classifier_agent,
    sentiment_agent,
    priority_agent,
    sla_agent,
  } = data;

  return (
    <div className="flex flex-col gap-3 animate-fade-in">
      <div className="flex items-center justify-between">
        <p className="section-title">AI Analysis · {data.ollama_model}</p>
        <button className="btn-ghost text-xs" onClick={run} disabled={loading}>
          {loading ? (
            <Spinner size="sm" />
          ) : (
            <svg
              className="w-3.5 h-3.5"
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
          Re-run
        </button>
      </div>

      {/* Response Agent */}
      {response_agent && (
        <AgentSection title="Response Agent" status={response_agent.status}>
          {response_agent.status === "ok" ? (
            <p className="text-sm text-text-muted whitespace-pre-wrap leading-relaxed">
              {response_agent.response}
            </p>
          ) : (
            <p className="text-xs text-danger">{response_agent.error}</p>
          )}
        </AgentSection>
      )}

      {/* Security Agent */}
      {security_agent && (
        <AgentSection title="Security Agent" status={security_agent.status}>
          <div className="flex flex-col gap-2">
            <div className="flex items-center gap-2 flex-wrap">
              <Badge
                colors={
                  security_agent.threat_detected
                    ? {
                        bg: "bg-danger/10",
                        text: "text-danger",
                        border: "border-danger/30",
                      }
                    : {
                        bg: "bg-success/10",
                        text: "text-success",
                        border: "border-success/30",
                      }
                }
              >
                {security_agent.threat_detected
                  ? "⚠ Threat Detected"
                  : "✓ No Threat"}
              </Badge>
              {security_agent.threat_level &&
                security_agent.threat_level !== "none" && (
                  <Badge>{security_agent.threat_level}</Badge>
                )}
            </div>
            <KV label="Recommendation" value={security_agent.recommendation} />
            {security_agent.threat_types?.length > 0 && (
              <div>
                <p className="text-xs text-text-faint mb-1">Threat types</p>
                <Tags items={security_agent.threat_types} />
              </div>
            )}
          </div>
        </AgentSection>
      )}

      {/* Classifier Agent */}
      {classifier_agent && (
        <AgentSection title="Classifier Agent" status={classifier_agent.status}>
          <div className="flex flex-col gap-2">
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-sm font-medium">
                {classifier_agent.category}
              </span>
              {classifier_agent.alternative_category && (
                <span className="text-xs text-text-faint">
                  alt: {classifier_agent.alternative_category}
                </span>
              )}
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs text-text-faint w-32">Confidence</span>
              <ProgressBar
                value={classifier_agent.category_confidence}
                className="flex-1 max-w-32"
              />
              <span className="text-xs text-text-muted tabular-nums">
                {pct(classifier_agent.category_confidence)}
              </span>
            </div>
            <KV label="Reasoning" value={classifier_agent.reasoning} />
            {classifier_agent.keywords_found?.length > 0 && (
              <div>
                <p className="text-xs text-text-faint mb-1">Keywords found</p>
                <Tags items={classifier_agent.keywords_found} />
              </div>
            )}
          </div>
        </AgentSection>
      )}

      {/* Sentiment Agent */}
      {sentiment_agent && (
        <AgentSection title="Sentiment Agent" status={sentiment_agent.status}>
          <div className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <Badge
                colors={
                  sentiment_agent.sentiment_level === "Negative"
                    ? {
                        bg: "bg-danger/10",
                        text: "text-danger",
                        border: "border-danger/30",
                      }
                    : sentiment_agent.sentiment_level === "Positive"
                      ? {
                          bg: "bg-success/10",
                          text: "text-success",
                          border: "border-success/30",
                        }
                      : {
                          bg: "bg-surface-3",
                          text: "text-text-muted",
                          border: "border-border",
                        }
                }
              >
                {sentiment_agent.sentiment_level}
              </Badge>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xs text-text-faint w-32">Frustration</span>
              <ProgressBar
                value={sentiment_agent.frustration_score}
                colorClass={
                  sentiment_agent.frustration_score > 0.6
                    ? "bg-danger"
                    : "bg-warning"
                }
                className="flex-1 max-w-32"
              />
              <span className="text-xs text-text-muted tabular-nums">
                {pct(sentiment_agent.frustration_score)}
              </span>
            </div>
            <KV label="Recommendation" value={sentiment_agent.recommendation} />
            {sentiment_agent.detected_emotions?.length > 0 && (
              <div>
                <p className="text-xs text-text-faint mb-1">
                  Detected emotions
                </p>
                <Tags items={sentiment_agent.detected_emotions} />
              </div>
            )}
          </div>
        </AgentSection>
      )}

      {/* Priority Agent */}
      {priority_agent && (
        <AgentSection title="Priority Agent" status={priority_agent.status}>
          <div className="flex flex-col gap-2">
            <div className="flex items-center gap-2">
              <Badge
                colors={
                  priorityColor[priority_agent.predicted_priority] ??
                  priorityColor.Medium
                }
              >
                {priority_agent.predicted_priority}
              </Badge>
              <span className="text-xs text-text-faint">
                {pct(priority_agent.confidence)} confidence
              </span>
            </div>
            <KV label="Impact" value={priority_agent.impact_assessment} />
            <KV label="SLA guidance" value={priority_agent.recommendation} />
            {priority_agent.urgency_signals?.length > 0 && (
              <div>
                <p className="text-xs text-text-faint mb-1">Urgency signals</p>
                <Tags items={priority_agent.urgency_signals} />
              </div>
            )}
          </div>
        </AgentSection>
      )}

      {/* SLA Agent */}
      {sla_agent && (
        <AgentSection title="SLA Agent" status={sla_agent.status}>
          <div className="flex flex-col gap-2">
            <div className="grid grid-cols-2 gap-3">
              <div className="card p-3 text-center">
                <p className="text-xs text-text-faint mb-0.5">First Response</p>
                <p className="text-lg font-semibold text-text">
                  {sla_agent.response_deadline_hours}h
                </p>
              </div>
              <div className="card p-3 text-center">
                <p className="text-xs text-text-faint mb-0.5">Resolution</p>
                <p className="text-lg font-semibold text-text">
                  {sla_agent.resolution_deadline_hours}h
                </p>
              </div>
            </div>
            <KV label="Category adj." value={sla_agent.adjusted_for_category} />
            <KV label="Escalation rule" value={sla_agent.escalation_rule} />
          </div>
        </AgentSection>
      )}
    </div>
  );
}
