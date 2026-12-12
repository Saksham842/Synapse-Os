"use client";

import React, { useState } from "react";
import {
  Zap,
  Play,
  Loader2,
  ChevronDown,
  ChevronRight,
  Radio,
  Shield,
  Clock,
  Cpu,
  TrendingUp,
  TrendingDown,
  Users,
  Mail,
} from "lucide-react";

const API_BASE =
  (typeof process !== "undefined" && process.env?.NEXT_PUBLIC_API_URL) ||
  "http://localhost:8000";

interface SalesRunResult {
  department: string;
  goal: string;
  target_desc: string;
  leads: Array<{
    name: string;
    title: string;
    company: string;
    fit_reason: string;
  }>;
  emails: Array<{
    recipient: string;
    subject: string;
    body: string;
    tokens: number;
  }>;
  elapsed_seconds: number;
  tokens_used: number;
  mode: "live" | "mock";
  allocation: {
    f_i: number;
    claimed_V: number;
    claimed_W: number;
    actual_W: number;
    deadline_s: number;
    reputation_before: number;
    reputation_after: number;
    pacing_delay_s: number;
    F_max: number;
  };
}

// Mode Badge - reads mode DIRECTLY from the API response, never inferred or hardcoded.
function ModeBadge({ mode }: { mode: "live" | "mock" | null }) {
  if (mode === null)
    return (
      <span
        style={{
          fontSize: 9,
          fontFamily: "monospace",
          padding: "2px 7px",
          borderRadius: 999,
          background: "rgba(124,147,255,0.12)",
          color: "#9AA2C9",
          border: "1px solid rgba(124,147,255,0.25)",
          letterSpacing: "0.1em",
        }}
      >
        IDLE
      </span>
    );

  if (mode === "live")
    return (
      <span
        style={{
          fontSize: 9,
          fontFamily: "monospace",
          padding: "2px 7px",
          borderRadius: 999,
          background: "rgba(16,185,129,0.18)",
          color: "#10B981",
          border: "1px solid rgba(16,185,129,0.45)",
          letterSpacing: "0.1em",
          fontWeight: 700,
          display: "inline-flex",
          alignItems: "center",
          gap: 4,
        }}
      >
        <span
          style={{
            width: 5,
            height: 5,
            borderRadius: "50%",
            background: "#10B981",
            display: "inline-block",
          }}
        />
        LIVE
      </span>
    );

  return (
    <span
      style={{
        fontSize: 9,
        fontFamily: "monospace",
        padding: "2px 7px",
        borderRadius: 999,
        background: "rgba(242,166,90,0.18)",
        color: "#F2A65A",
        border: "1px solid rgba(242,166,90,0.45)",
        letterSpacing: "0.1em",
        fontWeight: 700,
      }}
    >
      MOCK
    </span>
  );
}

// Simulated Badge - for non-Sales queen cards to make it visually unambiguous
export function SimulatedBadge() {
  return (
    <span
      style={{
        fontSize: 8,
        fontFamily: "monospace",
        padding: "1px 5px",
        borderRadius: 999,
        background: "rgba(100,110,140,0.18)",
        color: "#7A849A",
        border: "1px solid rgba(100,110,140,0.3)",
        letterSpacing: "0.1em",
      }}
    >
      SIMULATED
    </span>
  );
}

function RepDelta({ before, after }: { before: number; after: number }) {
  const delta = after - before;
  const color =
    Math.abs(delta) < 0.0001 ? "#9AA2C9" : delta > 0 ? "#10B981" : "#EF4444";
  const Icon = delta > 0 ? TrendingUp : TrendingDown;
  return (
    <span style={{ display: "inline-flex", alignItems: "center", gap: 3, color }}>
      <Icon style={{ width: 10, height: 10 }} />
      <span style={{ fontSize: 10, fontFamily: "monospace", fontWeight: 700 }}>
        {before.toFixed(3)} to {after.toFixed(3)}
      </span>
    </span>
  );
}

function CollapsibleSection({
  title,
  icon,
  count,
  color,
  children,
  defaultOpen = false,
}: {
  title: string;
  icon: React.ReactNode;
  count: number;
  color: string;
  children: React.ReactNode;
  defaultOpen?: boolean;
}) {
  const [open, setOpen] = useState(defaultOpen);
  return (
    <div style={{ borderRadius: 10, border: `1px solid ${color}30`, overflow: "hidden" }}>
      <button
        onClick={() => setOpen((p) => !p)}
        style={{
          width: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "8px 12px",
          background: `${color}12`,
          border: "none",
          cursor: "pointer",
          color: "#fff",
        }}
      >
        <span style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 11, fontWeight: 700, fontFamily: "monospace" }}>
          {icon}
          {title}
          <span style={{ background: `${color}30`, color, padding: "0 5px", borderRadius: 999, fontSize: 9 }}>
            {count}
          </span>
        </span>
        {open
          ? <ChevronDown style={{ width: 12, height: 12, color: "#9AA2C9" }} />
          : <ChevronRight style={{ width: 12, height: 12, color: "#9AA2C9" }} />}
      </button>
      {open && (
        <div style={{ padding: "10px 12px", display: "flex", flexDirection: "column", gap: 8, background: "rgba(14,17,38,0.7)" }}>
          {children}
        </div>
      )}
    </div>
  );
}

interface SalesAgentPanelProps {
  accentColor?: string;
  onModeChange?: (mode: "live" | "mock") => void;
}

export default function SalesAgentPanel({
  accentColor = "#7C93FF",
  onModeChange,
}: SalesAgentPanelProps) {
  const [running, setRunning] = useState(false);
  const [result, setResult] = useState<SalesRunResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [lastMode, setLastMode] = useState<"live" | "mock" | null>(null);

  const handleRun = async () => {
    setRunning(true);
    setError(null);
    try {
      const resp = await fetch(`${API_BASE}/agents/sales/run`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          goal: "Enterprise outbound lead generation",
          target_desc: "B2B SaaS companies with 50-200 employees",
          num_leads: 3,
          deadline_s: 20.0,
        }),
      });
      if (!resp.ok) {
        const err = await resp.text();
        throw new Error(`HTTP ${resp.status}: ${err}`);
      }
      const data: SalesRunResult = await resp.json();
      setResult(data);
      // Read mode DIRECTLY from the API response field - never infer or hardcode it
      setLastMode(data.mode);
      onModeChange?.(data.mode);
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setRunning(false);
    }
  };

  const alloc = result?.allocation;

  return (
    <div
      style={{
        borderRadius: 14,
        border: `1px solid ${accentColor}45`,
        background: "rgba(14,17,38,0.92)",
        backdropFilter: "blur(20px)",
        boxShadow: `0 0 28px ${accentColor}20`,
        overflow: "hidden",
      }}
    >
      {/* Header */}
      <div
        style={{
          padding: "12px 14px 10px",
          borderBottom: `1px solid ${accentColor}25`,
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          background: `${accentColor}0A`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <div
            style={{
              width: 8,
              height: 8,
              borderRadius: "50%",
              background: accentColor,
              boxShadow: `0 0 10px ${accentColor}`,
            }}
          />
          <span style={{ fontSize: 13, fontWeight: 700, color: "#fff", letterSpacing: "0.04em" }}>
            Sales Queen
          </span>
          <span
            style={{
              fontSize: 8,
              fontFamily: "monospace",
              color: "#9AA2C9",
              padding: "1px 5px",
              borderRadius: 3,
              background: "rgba(124,147,255,0.1)",
            }}
          >
            REAL AGENT
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 6 }}>
          <ModeBadge mode={lastMode} />
          <button
            id="sales-agent-run-btn"
            onClick={handleRun}
            disabled={running}
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 5,
              padding: "5px 12px",
              borderRadius: 999,
              border: `1px solid ${accentColor}`,
              background: running ? "rgba(124,147,255,0.08)" : `${accentColor}22`,
              color: running ? "#9AA2C9" : accentColor,
              fontSize: 10,
              fontFamily: "monospace",
              fontWeight: 700,
              cursor: running ? "not-allowed" : "pointer",
              letterSpacing: "0.08em",
              transition: "all 0.2s",
            }}
          >
            {running
              ? <Loader2 style={{ width: 11, height: 11 }} />
              : <Play style={{ width: 11, height: 11 }} />}
            {running ? "RUNNING..." : "RUN SALES AGENT"}
          </button>
        </div>
      </div>

      {/* Goal chip */}
      <div
        style={{
          padding: "7px 14px",
          borderBottom: `1px solid ${accentColor}15`,
          display: "flex",
          alignItems: "center",
          gap: 6,
        }}
      >
        <Zap style={{ width: 10, height: 10, color: accentColor }} />
        <span style={{ fontSize: 9, fontFamily: "monospace", color: "#9AA2C9" }}>Goal:</span>
        <span style={{ fontSize: 9, fontFamily: "monospace", color: "#CAD4FF" }}>
          B2B SaaS companies with 50-200 employees &middot; 3 leads &middot; 20s deadline
        </span>
      </div>

      {/* Error */}
      {error && (
        <div
          style={{
            margin: "10px 14px",
            padding: "8px 10px",
            borderRadius: 8,
            background: "rgba(239,68,68,0.12)",
            border: "1px solid rgba(239,68,68,0.35)",
            fontSize: 10,
            fontFamily: "monospace",
            color: "#EF4444",
          }}
        >
          {error}
        </div>
      )}

      {/* Pre-run idle state */}
      {!result && !running && !error && (
        <div style={{ padding: "20px 14px", textAlign: "center", color: "#5A6080" }}>
          <Radio style={{ width: 22, height: 22, margin: "0 auto 8px", display: "block" }} />
          <p style={{ fontSize: 10, fontFamily: "monospace", margin: 0 }}>
            Click <strong style={{ color: accentColor }}>RUN SALES AGENT</strong> to execute a real Nash-allocated lead generation task.
          </p>
          <p style={{ fontSize: 9, fontFamily: "monospace", color: "#444C6A", marginTop: 4 }}>
            Sales contends with 4 simulated Queens for compute. Returned f_i changes with load.
          </p>
        </div>
      )}

      {/* Loading */}
      {running && (
        <div style={{ padding: "16px 14px" }}>
          {["Bidding for Nash allocation...", "Worker 1: Lead Scraper...", "Worker 2: Outbound Drafter..."].map((step, i) => (
            <div
              key={step}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 8,
                padding: "6px 0",
                borderBottom: i < 2 ? "1px solid rgba(124,147,255,0.08)" : "none",
              }}
            >
              <Loader2 style={{ width: 10, height: 10, color: accentColor, flexShrink: 0 }} />
              <span style={{ fontSize: 10, fontFamily: "monospace", color: "#7A849A" }}>{step}</span>
            </div>
          ))}
        </div>
      )}

      {/* Results */}
      {result && alloc && (
        <div style={{ padding: "12px 14px", display: "flex", flexDirection: "column", gap: 10 }}>

          {/* Nash Allocation Telemetry */}
          <div
            style={{
              padding: "10px 12px",
              borderRadius: 10,
              border: `1px solid ${accentColor}25`,
              background: "rgba(20,24,64,0.6)",
            }}
          >
            <span
              style={{
                fontSize: 8,
                fontFamily: "monospace",
                textTransform: "uppercase",
                color: accentColor,
                letterSpacing: "0.12em",
                display: "block",
                marginBottom: 8,
              }}
            >
              Nash Allocation Result
            </span>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 6 }}>
              <div
                style={{
                  background: "rgba(14,17,38,0.8)",
                  borderRadius: 8,
                  padding: "7px 8px",
                  border: `1px solid ${accentColor}30`,
                }}
              >
                <Cpu style={{ width: 10, height: 10, color: accentColor, marginBottom: 2 }} />
                <div style={{ fontSize: 14, fontWeight: 800, color: accentColor, fontFamily: "monospace", lineHeight: 1 }}>
                  {alloc.f_i.toFixed(2)}
                </div>
                <div style={{ fontSize: 8, color: "#5A6080", fontFamily: "monospace" }}>f_i granted</div>
              </div>
              <div
                style={{
                  background: "rgba(14,17,38,0.8)",
                  borderRadius: 8,
                  padding: "7px 8px",
                  border: "1px solid rgba(242,166,90,0.25)",
                }}
              >
                <Clock style={{ width: 10, height: 10, color: "#F2A65A", marginBottom: 2 }} />
                <div style={{ fontSize: 14, fontWeight: 800, color: "#F2A65A", fontFamily: "monospace", lineHeight: 1 }}>
                  {alloc.pacing_delay_s.toFixed(2)}s
                </div>
                <div style={{ fontSize: 8, color: "#5A6080", fontFamily: "monospace" }}>pacing delay</div>
              </div>
              <div
                style={{
                  background: "rgba(14,17,38,0.8)",
                  borderRadius: 8,
                  padding: "7px 8px",
                  border: "1px solid rgba(16,185,129,0.25)",
                }}
              >
                <Radio style={{ width: 10, height: 10, color: "#10B981", marginBottom: 2 }} />
                <div style={{ fontSize: 14, fontWeight: 800, color: "#10B981", fontFamily: "monospace", lineHeight: 1 }}>
                  {result.elapsed_seconds.toFixed(1)}s
                </div>
                <div style={{ fontSize: 8, color: "#5A6080", fontFamily: "monospace" }}>elapsed</div>
              </div>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(2, 1fr)", gap: 6, marginTop: 6 }}>
              {[
                { label: "Tokens used", val: result.tokens_used.toLocaleString() },
                { label: "F_max", val: `${alloc.F_max.toFixed(1)} k-cyc/s` },
                { label: "W claimed / actual", val: `${alloc.claimed_W.toFixed(0)} / ${alloc.actual_W}` },
                { label: "V_eff", val: `${alloc.claimed_V.toFixed(1)} x rep` },
              ].map(({ label, val }) => (
                <div
                  key={label}
                  style={{
                    background: "rgba(14,17,38,0.6)",
                    borderRadius: 6,
                    padding: "5px 8px",
                    fontSize: 9,
                    fontFamily: "monospace",
                  }}
                >
                  <span style={{ color: "#5A6080" }}>{label}: </span>
                  <strong style={{ color: "#CAD4FF" }}>{val}</strong>
                </div>
              ))}
            </div>
          </div>

          {/* Reputation update */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "7px 10px",
              borderRadius: 8,
              background: "rgba(20,24,64,0.6)",
              border: "1px solid rgba(124,147,255,0.15)",
            }}
          >
            <span style={{ display: "inline-flex", alignItems: "center", gap: 5, fontSize: 9, fontFamily: "monospace", color: "#9AA2C9" }}>
              <Shield style={{ width: 10, height: 10, color: "#7C93FF" }} />
              Reputation after run:
            </span>
            <RepDelta before={alloc.reputation_before} after={alloc.reputation_after} />
          </div>

          {/* Generated Leads */}
          {result.leads.length > 0 && (
            <CollapsibleSection
              title="Generated Leads"
              icon={<Users style={{ width: 11, height: 11, color: "#38EF7D" }} />}
              count={result.leads.length}
              color="#38EF7D"
              defaultOpen={true}
            >
              {result.leads.map((lead, i) => (
                <div
                  key={i}
                  style={{
                    padding: "8px 10px",
                    borderRadius: 8,
                    background: "rgba(56,239,125,0.06)",
                    border: "1px solid rgba(56,239,125,0.2)",
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 3 }}>
                    <span style={{ fontSize: 11, fontWeight: 700, color: "#fff" }}>{lead.name}</span>
                    <span
                      style={{
                        fontSize: 8,
                        fontFamily: "monospace",
                        color: "#38EF7D",
                        padding: "1px 4px",
                        borderRadius: 3,
                        background: "rgba(56,239,125,0.12)",
                      }}
                    >
                      {lead.company}
                    </span>
                  </div>
                  <div style={{ fontSize: 9, fontFamily: "monospace", color: "#7A849A", marginBottom: 3 }}>{lead.title}</div>
                  <p style={{ fontSize: 9.5, color: "#CAD4FF", lineHeight: 1.4, margin: 0 }}>{lead.fit_reason}</p>
                </div>
              ))}
            </CollapsibleSection>
          )}

          {/* Outreach Emails */}
          {result.emails.length > 0 && (
            <CollapsibleSection
              title="Outreach Emails"
              icon={<Mail style={{ width: 11, height: 11, color: accentColor }} />}
              count={result.emails.length}
              color={accentColor}
              defaultOpen={false}
            >
              {result.emails.map((email, i) => (
                <div
                  key={i}
                  style={{
                    padding: "8px 10px",
                    borderRadius: 8,
                    background: `${accentColor}08`,
                    border: `1px solid ${accentColor}25`,
                  }}
                >
                  <div style={{ fontSize: 9, fontFamily: "monospace", color: "#9AA2C9", marginBottom: 2 }}>
                    To: <strong style={{ color: "#CAD4FF" }}>{email.recipient}</strong>
                  </div>
                  <div style={{ fontSize: 9, fontFamily: "monospace", color: accentColor, marginBottom: 5 }}>
                    {email.subject}
                  </div>
                  <p style={{ fontSize: 9.5, color: "#CAD4FF", lineHeight: 1.5, margin: "0 0 4px", whiteSpace: "pre-wrap" }}>
                    {email.body}
                  </p>
                  <span style={{ fontSize: 8, fontFamily: "monospace", color: "#444C6A" }}>~{email.tokens} tokens</span>
                </div>
              ))}
            </CollapsibleSection>
          )}
        </div>
      )}
    </div>
  );
}
