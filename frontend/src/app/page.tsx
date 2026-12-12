"use client";

import { useEffect, useState } from "react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type PlannedQueen = { id: string; name: string; workers: number; status: string };
type PipelineItem = {
  playbook_id: string;
  persona_name: string;
  doing_now: string;
  paused: boolean;
  reputation_ema: number;
  cost_usd: number;
};
type NightlyRow = { record_id: string; vendor: string; total: number; expense_matched: boolean; bank_matched: boolean };
type AskItem = { id: number; record_id: string; severity: string; defect_tags: string; autonomy_level: string };

type OverviewData = {
  approver_node: string;
  awaiting_approval: number;
  active_queen: { id: string; name: string; autonomy_ceiling: string; playbooks_active: number; awaiting_approval: number; status: string };
  planned_queens: PlannedQueen[];
};

type ConsoleData = {
  connected_tools: string[];
  autonomy_ceiling: string;
  pipeline: PipelineItem[];
  file_tree: string[];
  nightly_match: NightlyRow[];
  asks: AskItem[];
};

type DigestData = {
  digest_time: string;
  benchmark_label: string;
  what_came_in: number;
  what_went_out: { expense_matched: number; bank_matched: number };
  what_needs_your_yes: number;
  usd_saved_vs_baseline: number;
  monday_executive_brief: string;
};

export default function OperatorConsolePage() {
  const [zoom, setZoom] = useState<"overview" | "console">("overview");
  const [personaOn, setPersonaOn] = useState(true);
  const [selectedPlaybook, setSelectedPlaybook] = useState<string>("receipt_scanner");
  const [messageText, setMessageText] = useState("");
  const [statusNotice, setStatusNotice] = useState("");
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [consoleData, setConsoleData] = useState<ConsoleData | null>(null);
  const [digest, setDigest] = useState<DigestData | null>(null);

  async function loadAll() {
    try {
      const [ov, co, dg] = await Promise.all([
        fetch(`${API_BASE}/api/overview`).then((r) => r.json()),
        fetch(`${API_BASE}/api/console`).then((r) => r.json()),
        fetch(`${API_BASE}/api/digest`).then((r) => r.json()),
      ]);
      setOverview(ov);
      setConsoleData(co);
      setDigest(dg);
    } catch {
      // Keep UI usable if API is offline
    }
  }

  useEffect(() => {
    loadAll();
  }, []);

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
      setStatusNotice(`Item #${id} ${action}d`);
      await loadAll();
    }
  }

  const activeInspector = consoleData?.pipeline.find((p) => p.playbook_id === selectedPlaybook);

  return (
    <main className="mx-auto max-w-7xl p-6 space-y-6">
      <header className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
        <div className="flex items-center gap-3">
          <button
            onClick={() => setZoom("overview")}
            className={`px-3 py-1.5 rounded text-sm font-medium ${zoom === "overview" ? "bg-[#5B8DEF] text-white" : "bg-[#13161D] text-slate-300"}`}
          >
            OVERVIEW
          </button>
          <button
            onClick={() => setZoom("console")}
            className={`px-3 py-1.5 rounded text-sm font-medium ${zoom === "console" ? "bg-[#5B8DEF] text-white" : "bg-[#13161D] text-slate-300"}`}
          >
            3-PANE SWARM CONSOLE
          </button>
          <span className="rounded-full bg-amber-500/20 px-3 py-1 text-xs font-semibold text-amber-300">
            AWAITING APPROVAL: {overview?.awaiting_approval ?? 0}
          </span>
        </div>
        <div className="flex items-center gap-3">
          <label className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
            <input type="checkbox" checked={personaOn} onChange={(e) => setPersonaOn(e.target.checked)} />
            Persona Layer
          </label>
          <span className="rounded bg-[#13161D] px-2.5 py-1 text-xs font-mono text-emerald-300">
            CAP: HUMAN-ASSISTED
          </span>
        </div>
      </header>

      {statusNotice && (
        <div className="rounded border border-slate-700 bg-[#13161D] px-4 py-2 text-xs font-mono text-sky-300">
          {statusNotice}
        </div>
      )}

      {zoom === "overview" ? (
        <section className="space-y-6">
          <div className="grid gap-4 md:grid-cols-3">
            <div className="rounded-lg border border-[#5B8DEF] bg-[#13161D] p-4">
              <div className="text-xs font-mono text-[#5B8DEF]">HUMAN GATE</div>
              <h2 className="mt-1 text-lg font-semibold">{overview?.approver_node ?? "YOU · APPROVER"}</h2>
              <p className="mt-2 text-xs text-slate-400">Zero auto ledger writes. Mandatory sign-off on CRITICAL/HIGH exceptions.</p>
            </div>
            <div
              onClick={() => setZoom("console")}
              className="cursor-pointer rounded-lg border border-emerald-500/50 bg-[#13161D] p-4 hover:border-emerald-400"
            >
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-emerald-400">LIVE · PHASE-A</span>
                <span>{overview?.active_queen.autonomy_ceiling ?? "human-assisted"}</span>
              </div>
              <h2 className="mt-1 text-lg font-semibold">{overview?.active_queen.name ?? "Admin Controller (Back Office)"}</h2>
              <p className="mt-2 text-xs text-slate-300">Click to zoom into 3-Pane Swarm Console →</p>
            </div>
            {digest && (
              <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 text-xs space-y-1">
                <div className="font-mono text-[#5B8DEF]">{digest.digest_time} MORNING DIGEST ({digest.benchmark_label})</div>
                <div>1. What came in: <strong>{digest.what_came_in}</strong> receipts</div>
                <div>2. What went out: <strong>{digest.what_went_out.expense_matched}</strong> expense / <strong>{digest.what_went_out.bank_matched}</strong> bank</div>
                <div>3. What needs your yes: <strong>{digest.what_needs_your_yes}</strong> (USD saved: ${digest.usd_saved_vs_baseline.toFixed(4)})</div>
                <div className="pt-1 text-slate-400">{digest.monday_executive_brief}</div>
              </div>
            )}
          </div>

          <div>
            <h3 className="mb-3 text-sm font-semibold text-slate-300">Remaining 6 Department Queens (Unwired)</h3>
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
      ) : (
        <section className="space-y-6">
          <div className="rounded bg-[#13161D] px-4 py-2 text-xs font-mono text-slate-300">
            BACK OFFICE · CONNECTED TO {(consoleData?.connected_tools ?? ["QuickBooks", "Stripe", "Plaid"]).map((t) => `[${t}]`).join(" ")} · CAP: HUMAN-ASSISTED
          </div>

          <div className="grid gap-4 lg:grid-cols-3">
            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-2">
              <h3 className="text-sm font-semibold">1. Pipeline (Immutable IDs)</h3>
              {(consoleData?.pipeline ?? []).map((p) => (
                <button
                  key={p.playbook_id}
                  onClick={() => setSelectedPlaybook(p.playbook_id)}
                  className={`w-full text-left rounded border p-2.5 text-xs ${selectedPlaybook === p.playbook_id ? "border-[#5B8DEF] bg-slate-900" : "border-slate-800"}`}
                >
                  <div className="font-semibold">{personaOn ? p.persona_name : p.playbook_id}</div>
                  <div className="font-mono text-[11px] text-slate-400">id: {p.playbook_id} · EMA: {p.reputation_ema} · ${p.cost_usd.toFixed(2)}</div>
                  <div className="text-slate-300 mt-1">DOING NOW: {p.doing_now}</div>
                </button>
              ))}
            </div>

            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-2">
              <h3 className="text-sm font-semibold">2. File-Touch Tree (`workspace/finance-ops/`)</h3>
              <ul className="max-h-64 overflow-auto space-y-1 text-xs font-mono text-slate-300">
                {(consoleData?.file_tree ?? []).map((f) => (
                  <li key={f}>{f}</li>
                ))}
              </ul>
            </div>

            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-3">
              <h3 className="text-sm font-semibold">3. Live Per-Person Inspector Drawer</h3>
              {activeInspector ? (
                <div className="space-y-3 text-xs">
                  <div className="font-semibold text-sm">{personaOn ? activeInspector.persona_name : activeInspector.playbook_id}</div>
                  <div className="font-mono text-slate-400">Playbook ID: {activeInspector.playbook_id}</div>
                  <div>DOING NOW: <span className="text-emerald-300">{activeInspector.doing_now}</span></div>
                  <button
                    onClick={() => togglePause(activeInspector.playbook_id, activeInspector.paused)}
                    className="rounded bg-amber-600 px-3 py-1 font-medium text-white"
                  >
                    {activeInspector.paused ? "RESUME" : "PAUSE"}
                  </button>
                  <div className="space-y-1 pt-2 border-t border-slate-800">
                    <label className="block text-slate-400">Manager-routed MESSAGE (proposes PLAYBOOK.md diff)</label>
                    <input
                      value={messageText}
                      onChange={(e) => setMessageText(e.target.value)}
                      placeholder="e.g., Flag Fuel Card spikes > 15%"
                      className="w-full rounded border border-slate-700 bg-[#0B0D12] px-2 py-1 text-xs"
                    />
                    <button
                      onClick={() => sendManagerMessage(activeInspector.playbook_id)}
                      className="rounded bg-[#5B8DEF] px-3 py-1 font-medium text-white"
                    >
                      Send MESSAGE
                    </button>
                  </div>
                </div>
              ) : null}
            </div>
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4">
              <h3 className="mb-2 text-sm font-semibold">Nightly Match Table (Sample)</h3>
              <table className="w-full text-left text-xs font-mono">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400">
                    <th className="py-1">Record</th><th>Vendor</th><th>Total</th><th>Expense</th><th>Bank</th>
                  </tr>
                </thead>
                <tbody>
                  {(consoleData?.nightly_match ?? []).slice(0, 8).map((row) => (
                    <tr key={row.record_id} className="border-b border-slate-900">
                      <td className="py-1">{row.record_id}</td>
                      <td>{row.vendor}</td>
                      <td>${row.total.toFixed(2)}</td>
                      <td>{row.expense_matched ? "MATCH" : "OPEN"}</td>
                      <td>{row.bank_matched ? "MATCH" : "OPEN"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="rounded-lg border border-slate-800 bg-[#13161D] p-4 space-y-2">
              <h3 className="text-sm font-semibold">Context-Specific Asks (Approval Queue)</h3>
              <div className="max-h-64 overflow-auto space-y-2">
                {(consoleData?.asks ?? []).slice(0, 6).map((ask) => (
                  <div key={ask.id} className="rounded border border-slate-800 bg-[#0B0D12] p-2.5 text-xs flex items-center justify-between gap-2">
                    <div>
                      <div className="font-mono font-semibold">{ask.record_id} · {ask.severity}</div>
                      <div className="text-slate-400">tags: {ask.defect_tags}</div>
                    </div>
                    <div className="flex items-center gap-2">
                      <a href={`${API_BASE}/approve/${ask.id}`} target="_blank" className="text-[#5B8DEF] underline">0-Login</a>
                      <button onClick={() => decideAsk(ask.id, "approve")} className="rounded bg-emerald-700 px-2 py-1 text-white">Approve</button>
                      <button onClick={() => decideAsk(ask.id, "reject")} className="rounded bg-rose-700 px-2 py-1 text-white">Reject</button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      )}
    </main>
  );
}
