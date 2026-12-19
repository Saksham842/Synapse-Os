"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";

const Office3D = dynamic(() => import("../components/Office3D"), { ssr: false });

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type PlannedQueen = { id: string; name: string; workers: number; status: string };
type LiveQueen = { id: string; name: string; autonomy_ceiling: string; playbooks_active: number; awaiting_approval: number; status: string };
type PipelineItem = {
  playbook_id: string;
  persona_name: string;
  doing_now: string;
  paused: boolean;
  reputation_ema: number;
  cost_usd: number;
  hands_off_to: string;
  tools_in_use: string[];
  stats_3: { processed: number; matched: number; flagged: number };
};
type NightlyRow = { record_id: string; vendor: string; total: number; expense_matched: boolean; bank_matched: boolean };
type AskItem = { id: number; record_id: string; severity: string; defect_tags: string; autonomy_level: string };
type V2Savings = { baseline_usd: number; routed_usd: number; usd_saved: number; pct_saved: number; label: string };

type OverviewData = {
  approver_node: string;
  awaiting_approval: number;
  active_queen: LiveQueen;
  live_queens?: LiveQueen[];
  planned_queens: PlannedQueen[];
};

type ConsoleData = {
  queen_id?: string;
  queen_name?: string;
  connected_tools: string[];
  autonomy_ceiling: string;
  usd_saved_vs_baseline?: number;
  v2_savings?: V2Savings;
  allocator_share?: { allocated: number; f_max: number; pct: number };
  pipeline: PipelineItem[];
  file_tree: string[];
  nightly_match: NightlyRow[];
  nightly_kpi: { total: number; matched: number; open_exceptions: number; matched_pct: number };
  asks: AskItem[];
};

type DigestData = {
  digest_time: string;
  benchmark_label: string;
  what_came_in: number;
  what_went_out: { expense_matched: number; bank_matched: number };
  what_needs_your_yes: number;
  usd_saved_vs_baseline: number;
  v2_savings?: V2Savings;
  monday_executive_brief: string;
};

type AblationRung = {
  rung: string;
  label: string;
  status: string;
  cost_usd_list_price_estimate: number;
  tokens: number;
  latency_sec: number;
  accuracy: number | null;
  allocator_on?: Record<string, number>;
  allocator_off_equal_split?: Record<string, number>;
};

type StabilityEntry = { k_gain: number; k_effective: number; tail_spread: number; verdict: string };
type McStat = { mean: number; ci95: [number, number] };
type BenchmarksData = {
  ablation_v2: { benchmark: string; escalated_count: number; rungs: AblationRung[] };
  v4_error_breakdown?: { total_wrong: number; confident_wrong_toolbox: number; llm_errors: number };
  last_round_evidence?: {
    v2_allowlist_tradeoff: { total: number; escalated: number; escalation_rate: number; confident_wrong_toolbox: number };
    v4_allowlist_tradeoff: { total: number; escalated: number; escalation_rate: number; confident_wrong_toolbox: number; escalation_recall_on_novel: number };
    v5_holdout: { total: number; escalated: number; escalation_rate: number; confident_wrong_toolbox: number; escalation_recall_on_novel: number; final_accuracy: number };
    allocator_300_instances: {
      instances: number;
      seed: number;
      metrics: Record<string, { cost: McStat; lateness: McStat }>;
      fraction_nash_beats_both_cost_and_lateness: Record<string, number>;
    };
  };
  stability_uncapped: { f_max: number; total_demand: number; overall_verdict: string; results_by_k: Record<string, StabilityEntry> };
  stability_capped: { f_max: number; total_demand: number; cap_k_effective: number; scoring_rule: string; overall_verdict: string; results_by_k: Record<string, StabilityEntry> };
};

export default function OperatorConsolePage() {
  const [tab, setTab] = useState<"overview" | "console" | "benchmarks" | "digest" | "office3d">("overview");
  const [selectedQueen, setSelectedQueen] = useState<"back_office" | "sales_ops" | "marketing_ops">("back_office");
  const [personaOn, setPersonaOn] = useState(true);
  const [selectedPlaybook, setSelectedPlaybook] = useState<string>("receipt_scanner");
  const [messageText, setMessageText] = useState("");
  const [statusNotice, setStatusNotice] = useState("");
  const [batchRunning, setBatchRunning] = useState(false);
  const [webhookPreview, setWebhookPreview] = useState<string>("");
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [consoleData, setConsoleData] = useState<ConsoleData | null>(null);
  const [digest, setDigest] = useState<DigestData | null>(null);
  const [benchmarks, setBenchmarks] = useState<BenchmarksData | null>(null);

  async function loadAll(queenId: string = selectedQueen) {
    try {
      const [ov, co, dg, bm] = await Promise.all([
        fetch(`${API_BASE}/api/overview`).then((r) => r.json()),
        fetch(`${API_BASE}/api/console?queen=${queenId}`).then((r) => r.json()),
        fetch(`${API_BASE}/api/digest`).then((r) => r.json()),
        fetch(`${API_BASE}/api/benchmarks`).then((r) => r.json()),
      ]);
      setOverview(ov);
      setConsoleData(co);
      if (co?.pipeline?.length && !co.pipeline.some((p: PipelineItem) => p.playbook_id === selectedPlaybook)) {
        setSelectedPlaybook(co.pipeline[0].playbook_id);
      }
      setDigest(dg);
      setBenchmarks(bm);
    } catch {
      // Keep UI usable when API is offline
    }
  }

  async function selectQueenConsole(queenId: "back_office" | "sales_ops" | "marketing_ops") {
    setSelectedQueen(queenId);
    setTab("console");
    await loadAll(queenId);
  }

  useEffect(() => {
    loadAll();
    try {
      const es = new EventSource(`${API_BASE}/api/telemetry/stream`);
      es.onmessage = (ev) => {
        const msg = JSON.parse(ev.data);
        if (typeof msg.awaiting_approval === "number") {
          setOverview((prev) => (prev ? { ...prev, awaiting_approval: msg.awaiting_approval } : prev));
        }
      };
      return () => es.close();
    } catch {
      return undefined;
    }
  }, []);

  async function runLiveBatch() {
    setBatchRunning(true);
    setStatusNotice("Running deterministic 100-record Back Office batch ($0.00 toolbox/)...");
    try {
      const res = await fetch(`${API_BASE}/api/demo/run-batch`, { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        setStatusNotice(
          `Batch ${data.summary.task_id} complete: ${data.summary.expense_matched} expense / ${data.summary.bank_matched} bank matched, ${data.summary.escalated_count} escalated ($0.00)`
        );
        await loadAll();
      }
    } finally {
      setBatchRunning(false);
    }
  }

  async function togglePause(pbId: string, currentlyPaused: boolean) {
    const res = await fetch(`${API_BASE}/api/queen/pause`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ playbook_id: pbId, paused: !currentlyPaused }),
    });
    if (res.ok) {
      setStatusNotice(`${pbId} ${!currentlyPaused ? "paused" : "resumed"}`);
      await loadAll();
    }
  }

  async function sendManagerMessage(pbId: string) {
    if (!messageText.trim()) return;
    const res = await fetch(`${API_BASE}/api/queen/message`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ playbook_id: pbId, message: messageText }),
    });
    if (res.ok) {
      const data = await res.json();
      setStatusNotice(`Proposed PLAYBOOK.md diff: ${data.diff_path}`);
      setMessageText("");
    }
  }

  async function decideAsk(id: number, action: "approve" | "reject") {
    const reason = action === "approve" ? "Approved in console" : "Rejected in console — update PLAYBOOK.md";
    const res = await fetch(`${API_BASE}/api/approval/${id}/${action}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ reason }),
    });
    if (res.ok) {
      setStatusNotice(`Item #${id} ${action === "approve" ? "approved" : "rejected"}`);
      await loadAll();
    }
  }

  async function previewWebhook(id: number) {
    const res = await fetch(`${API_BASE}/api/approval/${id}/webhook-payload`);
    if (res.ok) {
      const data = await res.json();
      setWebhookPreview(JSON.stringify(data, null, 2));
    }
  }

  const activeInspector = consoleData?.pipeline.find((p) => p.playbook_id === selectedPlaybook);
  const v2Rungs = benchmarks?.ablation_v2?.rungs ?? [];
  const maxUsd = Math.max(...v2Rungs.map((r) => r.cost_usd_list_price_estimate), 0.0001);
  const allocRung = v2Rungs.find((r) => r.rung === "e_plus_allocator_2load");

  return (
    <main className="mx-auto max-w-[1440px] px-4 py-5 sm:px-6 space-y-6 overflow-x-hidden">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-4">
        <nav className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => setTab("overview")}
            className={`px-3 py-1.5 rounded text-xs sm:text-sm font-medium transition-colors ${tab === "overview" ? "bg-[#5B8DEF] text-white" : "bg-[#13161D] text-slate-300 hover:bg-slate-800"}`}
          >
            Overview Map
          </button>
          <span className="text-slate-600 text-xs">/</span>
          <button
            onClick={() => setTab("console")}
            className={`px-3 py-1.5 rounded text-xs sm:text-sm font-medium transition-colors ${tab === "console" ? "bg-[#5B8DEF] text-white" : "bg-[#13161D] text-slate-300 hover:bg-slate-800"}`}
          >
            Back Office Console
          </button>
          <button
            onClick={() => setTab("benchmarks")}
            className={`px-3 py-1.5 rounded text-xs sm:text-sm font-medium transition-colors ${tab === "benchmarks" ? "bg-[#5B8DEF] text-white" : "bg-[#13161D] text-slate-300 hover:bg-slate-800"}`}
          >
            Benchmarks &amp; Proof
          </button>
          <button
            onClick={() => setTab("digest")}
            className={`px-3 py-1.5 rounded text-xs sm:text-sm font-medium transition-colors ${tab === "digest" ? "bg-[#5B8DEF] text-white" : "bg-[#13161D] text-slate-300 hover:bg-slate-800"}`}
          >
            7:00 AM Digest
          </button>
          <button
            onClick={() => setTab("office3d")}
            className={`px-3 py-1.5 rounded text-xs sm:text-sm font-medium transition-colors ${tab === "office3d" ? "bg-[#5B8DEF] text-white" : "bg-[#13161D] text-slate-300 hover:bg-slate-800"}`}
          >
            3D Office
          </button>
        </nav>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={runLiveBatch}
            disabled={batchRunning}
            className="rounded bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 px-3 py-1.5 text-xs font-semibold text-white transition-colors"
          >
            {batchRunning ? "Running Batch..." : "Run Live Batch"}
          </button>
          <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
            <input type="checkbox" checked={personaOn} onChange={(e) => setPersonaOn(e.target.checked)} />
            Persona Layer
          </label>
          <span className="rounded bg-[#13161D] px-2.5 py-1 text-xs font-mono text-emerald-300 border border-slate-800">
            CAP: HUMAN-ASSISTED
          </span>
          <span className="rounded-full bg-amber-500/20 border border-amber-500/40 px-3 py-1 text-xs font-semibold text-amber-300">
            AWAITING APPROVAL: {overview?.awaiting_approval ?? 0}
          </span>
        </div>
      </header>

      {statusNotice && (
        <div className="rounded border border-slate-700 bg-[#13161D] px-4 py-2 text-xs font-mono text-sky-300">
          {statusNotice}
        </div>
      )}

      {tab === "overview" && (
        <section className="space-y-6">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="rounded-lg border border-[#5B8DEF] bg-[#13161D] p-5">
              <div className="text-xs font-mono text-[#5B8DEF]">HUMAN GATE</div>
              <h1 className="mt-1 text-lg font-semibold">{overview?.approver_node ?? "YOU · APPROVER"}</h1>
              <div className="mt-2 text-xs font-mono text-amber-300">Waiting on you: {overview?.awaiting_approval ?? 0}</div>
              <p className="mt-2 text-xs text-slate-400">Zero auto ledger writes. Mandatory sign-off on CRITICAL/HIGH exceptions.</p>
            </div>

            <div
              onClick={() => setTab("console")}
              className="cursor-pointer rounded-lg border border-emerald-500/50 bg-[#13161D] p-5 transition-transform hover:-translate-y-0.5 hover:border-emerald-400"
            >
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-emerald-400">LIVE · PHASE-A</span>
                <span>{overview?.active_queen.autonomy_ceiling ?? "human-assisted"}</span>
              </div>
              <h2 className="mt-1 text-lg font-semibold">{overview?.active_queen.name ?? "Admin Controller (Back Office)"}</h2>
              <div className="mt-2 text-xs text-slate-300">3 Playbooks · {overview?.awaiting_approval ?? 0} awaiting approval</div>
              <p className="mt-2 text-xs text-[#5B8DEF]">Open Back Office Console →</p>
            </div>

            {digest && (
              <div className="rounded-lg border border-slate-800 bg-[#13161D] p-5 text-xs space-y-1.5">
                <div className="font-mono text-[#5B8DEF]">{digest.digest_time} MORNING DIGEST ({digest.benchmark_label})</div>
                <div>1. What came in: <strong>{digest.what_came_in}</strong> receipts</div>
                <div>2. What went out: <strong>{digest.what_went_out.expense_matched}</strong> expense / <strong>{digest.what_went_out.bank_matched}</strong> bank</div>
                <div>
                  3. What needs your yes: <strong>{digest.what_needs_your_yes}</strong>
                  {digest.v2_savings ? ` (v2 saved: $${digest.v2_savings.baseline_usd.toFixed(6)} → $${digest.v2_savings.routed_usd.toFixed(6)}, -${digest.v2_savings.pct_saved}%)` : ""}
                </div>
              </div>
            )}
          </div>

          <div>
            <h3 className="mb-3 text-sm font-semibold text-emerald-300">Live Department Queens (3 Active · Shared Nash Allocator)</h3>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {(overview?.live_queens ?? [overview?.active_queen].filter(Boolean)).map((q) => (
                q && (
                  <button
                    key={q.id}
                    onClick={() => selectQueenConsole(q.id as "back_office" | "sales_ops" | "marketing_ops")}
                    className="text-left rounded-lg border border-emerald-500/40 bg-[#13161D] p-4 transition-transform hover:-translate-y-0.5 hover:border-emerald-400"
                  >
                    <div className="flex items-center justify-between text-[11px] font-mono">
                      <span className="text-emerald-400">LIVE · {q.status}</span>
                      <span>{q.autonomy_ceiling}</span>
                    </div>
                    <div className="mt-1 font-semibold">{q.name}</div>
                    <div className="mt-1 text-xs text-slate-300">{q.playbooks_active} Playbooks · {q.awaiting_approval} awaiting approval</div>
                    <div className="mt-2 text-xs text-[#5B8DEF]">Open {q.name} →</div>
                  </button>
                )
              ))}
            </div>
          </div>

          <div>
            <h3 className="mb-3 text-sm font-semibold text-slate-300">7-Queen Workforce Map — Remaining 4 Planned Queens</h3>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {(overview?.planned_queens ?? []).map((q) => (
                <div key={q.id} className="rounded-lg border border-slate-800 bg-[#13161D] p-4">
                  <div className="text-[11px] font-mono text-amber-300">{q.status}</div>
                  <div className="mt-1 font-medium">{q.name}</div>
                  <div className="text-xs text-slate-400">{q.workers} Playbook Packages</div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {tab === "console" && (
        <section className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-2 rounded bg-[#13161D] border border-slate-800 px-4 py-2.5 text-xs font-mono text-slate-300">
            <div>
              {(consoleData?.queen_name ?? "BACK OFFICE · ADMIN CONTROLLER").toUpperCase()} · CONNECTED TO {(consoleData?.connected_tools ?? ["QuickBooks", "Stripe", "Plaid"]).map((t) => `[${t}]`).join(" ")} · CAP: HUMAN-ASSISTED
            </div>
            <div className="flex flex-wrap items-center gap-1.5">
              {(["back_office", "sales_ops", "marketing_ops"] as const).map((qid) => (
                <button
                  key={qid}
                  onClick={() => selectQueenConsole(qid)}
                  className={`rounded px-2 py-1 text-[11px] ${selectedQueen === qid ? "bg-[#5B8DEF] text-white" : "bg-[#0B0D12] text-slate-300 hover:bg-slate-800"}`}
                >
                  {qid === "back_office" ? "Back Office" : qid === "sales_ops" ? "Sales Ops" : "Marketing Swarm"}
                </button>
              ))}
              {consoleData?.allocator_share && (
                <span className="rounded bg-[#0B0D12] border border-slate-700 px-2 py-1 text-[11px] text-sky-300">
                  ALLOCATOR: {consoleData.allocator_share.allocated.toFixed(2)} / {consoleData.allocator_share.f_max} ({consoleData.allocator_share.pct}%)
                </span>
              )}
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-3">
            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-2.5">
              <h2 className="text-sm font-semibold">
                {selectedQueen === "back_office" ? "1. Pipeline (Admin Controller)" : `1. Pipeline (${consoleData?.queen_name ?? selectedQueen})`}
              </h2>
              {(consoleData?.pipeline ?? []).map((p) => (
                <button
                  key={p.playbook_id}
                  onClick={() => setSelectedPlaybook(p.playbook_id)}
                  className={`w-full text-left rounded border p-3 text-xs transition-colors ${selectedPlaybook === p.playbook_id ? "border-[#5B8DEF] bg-[#0B0D12]" : "border-slate-800 hover:border-slate-700"}`}
                >
                  <div className="font-semibold">{personaOn ? p.persona_name : p.playbook_id}</div>
                  <div className="font-mono text-[11px] text-slate-400 mt-0.5">id: {p.playbook_id} · EMA: {p.reputation_ema}</div>
                  <div className="text-slate-300 mt-1">DOING NOW: {p.doing_now}</div>
                </button>
              ))}
            </div>

            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-3">
              <h2 className="text-sm font-semibold">2. File-Touch Tree &amp; Nightly Match</h2>
              {consoleData?.nightly_kpi && (
                <div className="space-y-2">
                  <div className="grid grid-cols-3 gap-2 text-center font-mono text-xs">
                    <div className="rounded bg-[#0B0D12] p-2"><div className="text-slate-400">TOTAL</div><div className="font-semibold">{consoleData.nightly_kpi.total}</div></div>
                    <div className="rounded bg-[#0B0D12] p-2"><div className="text-slate-400">MATCHED</div><div className="font-semibold text-emerald-400">{consoleData.nightly_kpi.matched}</div></div>
                    <div className="rounded bg-[#0B0D12] p-2"><div className="text-slate-400">OPEN</div><div className="font-semibold text-amber-300">{consoleData.nightly_kpi.open_exceptions}</div></div>
                  </div>
                  <div className="text-[11px] font-mono text-slate-300">
                    0% → 100% MATCHED ({consoleData.nightly_kpi.matched_pct}%)
                  </div>
                  <div className="h-2 w-full rounded bg-slate-800 overflow-hidden">
                    <div className="h-full bg-emerald-500 transition-all duration-700" style={{ width: `${consoleData.nightly_kpi.matched_pct}%` }} />
                  </div>
                </div>
              )}
              <ul className="max-h-44 overflow-auto space-y-1 text-xs font-mono text-slate-300 border-t border-slate-800 pt-2">
                {(consoleData?.file_tree ?? []).map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            </div>

            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 flex flex-col justify-between space-y-3">
              <div className="space-y-3">
                <h2 className="text-sm font-semibold">3. Live Per-Person Inspector Drawer</h2>
                {activeInspector ? (
                  <div className="space-y-2.5 text-xs">
                    <div className="font-semibold text-sm">{personaOn ? activeInspector.persona_name : activeInspector.playbook_id}</div>
                    <div className="font-mono text-slate-400">Playbook ID: {activeInspector.playbook_id}</div>
                    <div>DOING NOW: <span className="text-emerald-300">{activeInspector.doing_now}</span></div>
                    <div className="grid grid-cols-3 gap-1.5 text-center font-mono text-[11px]">
                      <div className="rounded bg-[#0B0D12] p-1.5">IN: {activeInspector.stats_3.processed}</div>
                      <div className="rounded bg-[#0B0D12] p-1.5">OK: {activeInspector.stats_3.matched}</div>
                      <div className="rounded bg-[#0B0D12] p-1.5">ASK: {activeInspector.stats_3.flagged}</div>
                    </div>
                    <div className="font-mono text-[11px] text-slate-300">HANDS OFF TO: {activeInspector.hands_off_to}</div>
                    <div className="font-mono text-[11px] text-slate-300">TOOLS IN USE: {activeInspector.tools_in_use.join(", ")}</div>
                    <button
                      onClick={() => togglePause(activeInspector.playbook_id, activeInspector.paused)}
                      className="rounded bg-amber-600 hover:bg-amber-500 px-3 py-1 font-medium text-white"
                    >
                      {activeInspector.paused ? "RESUME" : "PAUSE"}
                    </button>
                    <div className="space-y-1.5 pt-2 border-t border-slate-800">
                      <label className="block text-slate-400">Manager-routed MESSAGE (proposes PLAYBOOK.md diff)</label>
                      <input
                        value={messageText}
                        onChange={(e) => setMessageText(e.target.value)}
                        placeholder="e.g., Flag Fuel Card spikes > 15%"
                        className="w-full rounded border border-slate-700 bg-[#0B0D12] px-2.5 py-1.5 text-xs"
                      />
                      <button
                        onClick={() => sendManagerMessage(activeInspector.playbook_id)}
                        className="rounded bg-[#5B8DEF] hover:bg-blue-500 px-3 py-1 font-medium text-white"
                      >
                        Send MESSAGE
                      </button>
                    </div>
                  </div>
                ) : null}
              </div>
              <div className="border-t border-slate-800 pt-2 text-xs font-mono text-emerald-400">
                STEP USD COST: $0.00 (deterministic toolbox/)
              </div>
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 overflow-x-auto">
              <h3 className="mb-2 text-sm font-semibold">Nightly Match Table (Side-by-Side)</h3>
              <table className="w-full text-left text-xs font-mono">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400">
                    <th className="py-1.5">Record</th><th>Vendor</th><th>Total</th><th>Expense</th><th>Bank</th>
                  </tr>
                </thead>
                <tbody>
                  {(consoleData?.nightly_match ?? []).slice(0, 8).map((row) => (
                    <tr key={row.record_id} className="border-b border-slate-900">
                      <td className="py-1.5">{row.record_id}</td>
                      <td>{row.vendor}</td>
                      <td>${row.total.toFixed(2)}</td>
                      <td>{row.expense_matched ? "MATCH" : "OPEN"}</td>
                      <td>{row.bank_matched ? "MATCH" : "OPEN"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-2.5">
              <h3 className="text-sm font-semibold">Context-Specific Asks (Review &gt; / Decide &gt;)</h3>
              <div className="max-h-64 overflow-auto space-y-2">
                {(consoleData?.asks ?? []).slice(0, 6).map((ask) => (
                  <div key={ask.id} className="rounded border border-slate-800 bg-[#0B0D12] p-2.5 text-xs flex flex-wrap items-center justify-between gap-2">
                    <div>
                      <div className="font-mono font-semibold">{ask.record_id} · {ask.severity}</div>
                      <div className="text-slate-400">tags: {ask.defect_tags}</div>
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <button onClick={() => previewWebhook(ask.id)} className="text-sky-400 underline">0-Login Webhook</button>
                      <a href={`${API_BASE}/approve/${ask.id}`} target="_blank" className="text-[#5B8DEF] underline">Review &gt;</a>
                      <button onClick={() => decideAsk(ask.id, "approve")} className="rounded bg-emerald-700 px-2 py-1 text-white">Decide &gt; Approve</button>
                      <button onClick={() => decideAsk(ask.id, "reject")} className="rounded bg-rose-700 px-2 py-1 text-white">Reject</button>
                    </div>
                  </div>
                ))}
              </div>
              {webhookPreview && (
                <pre className="max-h-40 overflow-auto rounded bg-[#0B0D12] p-2 text-[11px] font-mono text-slate-300 border border-slate-800">
                  {webhookPreview}
                </pre>
              )}
            </div>
          </div>
        </section>
      )}

      {tab === "benchmarks" && (
        <section className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h1 className="text-lg font-semibold">Benchmarks &amp; Proof ({benchmarks?.ablation_v2?.benchmark ?? "SYNTHETIC_BENCHMARK_V2_100"})</h1>
              <p className="text-xs text-slate-400">All USD values are Groq list-price estimates (n=1 live LLM runs) on synthetic Finance-Ops records.</p>
            </div>
            <div className="flex flex-wrap gap-2 text-xs font-mono">
              <span className="rounded bg-emerald-500/20 border border-emerald-500/40 px-2.5 py-1 text-emerald-300">-71.9% cost / 5x faster</span>
              <span className="rounded bg-slate-800 border border-slate-700 px-2.5 py-1 text-slate-300">Compression: +4.2% (kept OFF)</span>
              <span className="rounded bg-emerald-500/15 border border-emerald-500/30 px-2.5 py-1 text-emerald-300">
                All toolbox errors: {benchmarks?.v4_error_breakdown?.confident_wrong_toolbox ?? 0} confident-wrong
              </span>
            </div>
          </div>

          {/* Card A: 5-Rung v2 Ablation Table */}
          <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 overflow-x-auto space-y-4">
            <h2 className="text-sm font-semibold">1. 5-Rung v2 Ablation Table &amp; Cost Comparison</h2>
            <table className="w-full text-left text-xs font-mono">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400">
                  <th className="py-2">Rung</th><th>USD (list-price)</th><th>Bar</th><th>Tokens</th><th>Latency</th><th>Accuracy</th>
                </tr>
              </thead>
              <tbody>
                {v2Rungs.map((r) => (
                  <tr key={r.rung} className="border-b border-slate-900">
                    <td className="py-2 pr-3 font-sans text-slate-200">{r.label}</td>
                    <td className="py-2 pr-3 text-emerald-300">${r.cost_usd_list_price_estimate.toFixed(6)}</td>
                    <td className="py-2 pr-3 w-36">
                      <div className="h-2 w-full rounded bg-slate-800 overflow-hidden">
                        <div className="h-full bg-[#5B8DEF]" style={{ width: `${Math.round((r.cost_usd_list_price_estimate / maxUsd) * 100)}%` }} />
                      </div>
                    </td>
                    <td className="py-2 pr-3">{r.tokens}</td>
                    <td className="py-2 pr-3">{r.latency_sec.toFixed(2)}s</td>
                    <td className="py-2">{r.accuracy !== null ? `${(r.accuracy * 100).toFixed(1)}%` : "N/A"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            {/* Card B: Allow-List Hold-Out Evolution */}
            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-3">
              <h2 className="text-sm font-semibold">2. Allow-List Hold-Out Evolution (v3 → v4 → v5)</h2>
              <div className="space-y-2 text-xs font-mono">
                <div className="rounded bg-[#0B0D12] p-2.5 border border-slate-800">
                  <span className="text-rose-400">v3 pre-fix:</span> 0.20 recall / 10 confident-wrong (0.60 toolbox acc on noisy)
                </div>
                <div className="rounded bg-[#0B0D12] p-2.5 border border-slate-800">
                  <span className="text-amber-300">v4 blocklist → allow-list:</span> 0.80 → {benchmarks?.last_round_evidence?.v4_allowlist_tradeoff?.escalation_recall_on_novel?.toFixed(2) ?? "1.00"} recall ({benchmarks?.v4_error_breakdown?.confident_wrong_toolbox ?? 0} confident-wrong)
                </div>
                <div className="rounded bg-[#0B0D12] p-2.5 border border-emerald-500/40">
                  <span className="text-emerald-400">v5 allow-list (unseen):</span>{" "}
                  {benchmarks?.last_round_evidence?.v5_holdout?.escalation_recall_on_novel?.toFixed(2) ?? "1.00"} recall /{" "}
                  {benchmarks?.last_round_evidence?.v5_holdout?.confident_wrong_toolbox ?? 0} confident-wrong /{" "}
                  {benchmarks?.last_round_evidence?.v5_holdout?.final_accuracy?.toFixed(2) ?? "0.90"} accuracy
                </div>
              </div>
            </div>

            {/* Card C: 300-Run 5-Queen Allocator Monte Carlo */}
            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-3 overflow-x-auto">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h2 className="text-sm font-semibold">3. {benchmarks?.last_round_evidence?.allocator_300_instances?.instances ?? 300}-Run 5-Queen Allocator MC</h2>
                <div className="flex flex-wrap gap-1.5 text-[11px] font-mono">
                  <span className="rounded bg-[#0B0D12] px-2 py-0.5 text-emerald-300">100% vs FCFS</span>
                  <span className="rounded bg-[#0B0D12] px-2 py-0.5 text-emerald-300">83% vs Proportional</span>
                  <span className="rounded bg-[#0B0D12] px-2 py-0.5 text-amber-300">18.7% vs Equal</span>
                </div>
              </div>
              <table className="w-full text-left text-xs font-mono">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400">
                    <th className="py-1.5">Method</th><th>Cost Mean (95% CI)</th><th>Lateness Mean (95% CI)</th>
                  </tr>
                </thead>
                <tbody>
                  {(["nash", "equal", "proportional", "fcfs"] as const).map((m) => {
                    const row = benchmarks?.last_round_evidence?.allocator_300_instances?.metrics?.[m];
                    if (!row) return null;
                    return (
                      <tr key={m} className="border-b border-slate-900">
                        <td className="py-1.5 font-semibold">{m}</td>
                        <td>{row.cost.mean.toFixed(4)} [{row.cost.ci95[0]}, {row.cost.ci95[1]}]</td>
                        <td>{row.lateness.mean.toFixed(4)} [{row.lateness.ci95[0]}, {row.lateness.ci95[1]}]</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>

          {/* Card D: Stability Lab Before vs. After */}
          <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-3">
            <h2 className="text-sm font-semibold">4. Stability Lab Before vs. After (F_max=55 vs 152 Demand)</h2>
            <div className="grid gap-3 sm:grid-cols-2 text-xs font-mono">
              <div className="rounded bg-[#0B0D12] p-3 border border-rose-500/40">
                <div className="text-rose-400 font-semibold">Uncapped ({benchmarks?.stability_uncapped?.overall_verdict ?? "FAIL"})</div>
                {Object.entries(benchmarks?.stability_uncapped?.results_by_k ?? {}).map(([k, v]) => (
                  <div key={k} className="mt-1">K={k}: {v.verdict} (spread={v.tail_spread.toFixed(4)})</div>
                ))}
              </div>
              <div className="rounded bg-[#0B0D12] p-3 border border-emerald-500/40">
                <div className="text-emerald-400 font-semibold">Post-hoc Capped k_eff &lt;= 1.0 ({benchmarks?.stability_capped?.overall_verdict ?? "PASS"})</div>
                {Object.entries(benchmarks?.stability_capped?.results_by_k ?? {}).map(([k, v]) => (
                  <div key={k} className="mt-1">K={k}: {v.verdict} (spread={v.tail_spread.toFixed(4)})</div>
                ))}
              </div>
            </div>
          </div>
        </section>
      )}

      {tab === "digest" && digest && (
        <section className="space-y-4">
          <div className="rounded-lg border border-slate-800 bg-[#13161D] p-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <h1 className="text-lg font-semibold">{digest.digest_time} Morning Decision Digest</h1>
              <span className="text-xs font-mono text-[#5B8DEF]">{digest.benchmark_label}</span>
            </div>
            <div className="grid gap-4 md:grid-cols-3 text-sm">
              <div className="rounded bg-[#0B0D12] p-4 border border-slate-800">
                <div className="text-xs font-mono text-slate-400">1. WHAT CAME IN</div>
                <div className="mt-1 text-2xl font-semibold">{digest.what_came_in} receipts</div>
              </div>
              <div className="rounded bg-[#0B0D12] p-4 border border-slate-800">
                <div className="text-xs font-mono text-slate-400">2. WHAT WENT OUT</div>
                <div className="mt-1 text-2xl font-semibold text-emerald-400">{digest.what_went_out.expense_matched} / {digest.what_went_out.bank_matched}</div>
                <div className="text-xs text-slate-400">expense / bank matched</div>
              </div>
              <div className="rounded bg-[#0B0D12] p-4 border border-slate-800">
                <div className="text-xs font-mono text-slate-400">3. WHAT NEEDS YOUR YES</div>
                <div className="mt-1 text-2xl font-semibold text-amber-300">{digest.what_needs_your_yes} items</div>
                {digest.v2_savings && (
                  <div className="text-xs font-mono text-emerald-300 mt-1">
                    ${digest.v2_savings.baseline_usd.toFixed(6)} → ${digest.v2_savings.routed_usd.toFixed(6)} (-{digest.v2_savings.pct_saved}%)
                  </div>
                )}
              </div>
            </div>
            <div className="rounded bg-[#0B0D12] p-4 border border-slate-800 text-xs font-mono text-slate-300">
              MONDAY EXECUTIVE BRIEF: {digest.monday_executive_brief}
            </div>
          </div>
        </section>
      )}
      {tab === "office3d" && (
        <section className="space-y-4">
          <div className="grid gap-4 lg:grid-cols-3">
            <div className="lg:col-span-2">
              <Office3D
                pipeline={consoleData?.pipeline ?? []}
                asks={consoleData?.asks ?? []}
                liveQueens={(overview?.live_queens ?? (overview?.active_queen ? [overview.active_queen] : [])) as LiveQueen[]}
                selectedQueen={selectedQueen}
                onSelectQueen={(qid) => {
                  setSelectedQueen(qid);
                  loadAll(qid);
                }}
                selectedPlaybook={selectedPlaybook}
                onSelectPlaybook={setSelectedPlaybook}
                awaitingApproval={overview?.awaiting_approval ?? 0}
                fileCount={consoleData?.file_tree?.length ?? 0}
                totalRecords={consoleData?.nightly_kpi?.total ?? 100}
                matchedCount={consoleData?.nightly_kpi?.matched ?? 100}
                matchedPct={consoleData?.nightly_kpi?.matched_pct ?? 100}
                pctSaved={digest?.v2_savings?.pct_saved ?? 71.9}
                personaOn={personaOn}
              />
            </div>

            {/* Right-Side Slide-Over Inspector Drawer (matches video 00:11) */}
            <div className="rounded-xl border border-slate-200 bg-white text-slate-900 p-4 space-y-3 shadow-sm">
              <div className="text-[11px] font-mono text-slate-500">
                Floor &gt; {consoleData?.queen_name ?? "Back Office"} &gt; {activeInspector ? (personaOn ? activeInspector.persona_name.split(" · ")[0] : activeInspector.playbook_id) : "Maya"}
              </div>
              {activeInspector ? (
                <div className="space-y-3 text-xs">
                  <div className="flex items-center justify-between">
                    <div className="font-bold text-base">{personaOn ? activeInspector.persona_name : activeInspector.playbook_id}</div>
                    <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-semibold text-emerald-700">
                      {activeInspector.paused ? "Paused" : "Working"}
                    </span>
                  </div>
                  <div className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                    <div className="text-[10px] font-mono text-slate-500">DOING NOW</div>
                    <div className="font-medium text-slate-800 mt-0.5">{activeInspector.doing_now}</div>
                  </div>
                  <div className="grid grid-cols-3 gap-2 text-center font-mono text-[11px]">
                    <div className="rounded bg-slate-50 border border-slate-200 p-2"><div className="text-slate-500 text-[10px]">PROCESSED</div><div className="font-bold text-sm">{activeInspector.stats_3.processed}</div></div>
                    <div className="rounded bg-slate-50 border border-slate-200 p-2"><div className="text-slate-500 text-[10px]">MATCHED</div><div className="font-bold text-sm text-emerald-600">{activeInspector.stats_3.matched}</div></div>
                    <div className="rounded bg-slate-50 border border-slate-200 p-2"><div className="text-slate-500 text-[10px]">FLAGGED</div><div className="font-bold text-sm text-amber-600">{activeInspector.stats_3.flagged}</div></div>
                  </div>
                  <div className="rounded-lg bg-slate-50 border border-slate-200 p-2.5">
                    <div className="text-[10px] font-mono text-slate-500 mb-1">ACTIVITY, LAST 30 MINUTES</div>
                    <svg viewBox="0 0 200 36" className="w-full h-9">
                      <polyline fill="none" stroke="#2563EB" strokeWidth="2" points="0,28 30,22 60,25 90,14 120,18 150,8 180,12 200,6" />
                    </svg>
                  </div>
                  <div className="font-mono text-[11px] text-slate-600">HANDS OFF TO: <span className="text-slate-900 font-semibold">{activeInspector.hands_off_to}</span></div>
                  <div className="font-mono text-[11px] text-slate-600">TOOLS IN USE: <span className="text-slate-900">{activeInspector.tools_in_use.join(", ")}</span></div>
                  <div className="space-y-1.5 pt-2 border-t border-slate-200">
                    <label className="block text-[11px] font-medium text-slate-600">MESSAGE {personaOn ? activeInspector.persona_name.split(" · ")[0].toUpperCase() : activeInspector.playbook_id}</label>
                    <input
                      value={messageText}
                      onChange={(e) => setMessageText(e.target.value)}
                      placeholder="Propose PLAYBOOK.md rule change..."
                      className="w-full rounded border border-slate-300 bg-white px-2.5 py-1.5 text-xs text-slate-900"
                    />
                    <div className="flex gap-2">
                      <button onClick={() => sendManagerMessage(activeInspector.playbook_id)} className="rounded bg-blue-600 hover:bg-blue-700 px-3 py-1.5 font-medium text-white">Send</button>
                      <button onClick={() => togglePause(activeInspector.playbook_id, activeInspector.paused)} className="rounded bg-slate-200 hover:bg-slate-300 px-3 py-1.5 font-medium text-slate-800">{activeInspector.paused ? "Resume" : "Pause"}</button>
                    </div>
                  </div>
                </div>
              ) : null}
            </div>
          </div>

          {/* Bottom Horizontal Asks Strip (matches video) */}
          <div className="flex gap-3 overflow-x-auto pb-2">
            {(consoleData?.asks ?? []).slice(0, 5).map((ask) => (
              <div key={ask.id} className="min-w-[270px] rounded-xl border border-slate-200 bg-white p-3 text-slate-900 shadow-sm space-y-2">
                <div className="flex items-center justify-between text-[11px] font-mono">
                  <span className="font-bold text-amber-600">{selectedQueen.toUpperCase()} ASKS · {ask.severity}</span>
                  <span className="text-slate-400">#{ask.id}</span>
                </div>
                <div className="text-xs font-medium">{ask.record_id}: {ask.defect_tags}</div>
                <div className="flex gap-2">
                  <button onClick={() => decideAsk(ask.id, "approve")} className="rounded bg-blue-600 px-2.5 py-1 text-[11px] font-semibold text-white">Decide &gt; Approve</button>
                  <button onClick={() => decideAsk(ask.id, "reject")} className="rounded bg-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-800">Reject</button>
                </div>
              </div>
            ))}
          </div>
        </section>
      )}
    </main>
  );
}
