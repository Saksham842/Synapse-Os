"""Last evidence round: allow-list trade-off, v5 hold-out, 300x 5-queen Monte Carlo."""

from __future__ import annotations

import json
import math
import os
import random
import statistics
from collections import Counter
from pathlib import Path

from benchmarks.run_baseline import _require_env, call_groq_chat, load_env_file, load_written_rules
from src.paths import ensure_toolbox_paths
from src.subsystems.allocator import WorkloadBid, solve_nash_usd_allocation

ensure_toolbox_paths()

from parse_normalize import normalize_receipt
from verify_done_means import verify_receipts


def _mean_ci95(vals: list[float]) -> dict:
    m = statistics.mean(vals)
    s = statistics.stdev(vals)
    half = 1.96 * s / math.sqrt(len(vals))
    return {"mean": round(m, 4), "ci95": [round(m - half, 4), round(m + half, 4)]}


def _eval_alloc(allocs: dict[str, float], bids: list[WorkloadBid], w2: float = 0.01, w3: float = 2.0) -> tuple[float, float]:
    cost = sum(w2 * (allocs[b.name] ** 2) for b in bids)
    lateness = sum(max(0.0, (b.work_tokens / max(allocs[b.name], 1e-6)) - b.deadline_sec) for b in bids)
    return cost, lateness


def run_monte_carlo_300(seed: int = 2026, n_instances: int = 300) -> dict:
    rng = random.Random(seed)
    methods = ("nash", "equal", "proportional", "fcfs")
    costs = {m: [] for m in methods}
    lats = {m: [] for m in methods}
    beats = {"equal": 0, "proportional": 0, "fcfs": 0}

    for _ in range(n_instances):
        n_q = 5
        f_min = 2.0
        bids = [
            WorkloadBid(
                name=f"queen_{i}",
                v_claimed=round(rng.uniform(3.0, 20.0), 2),
                work_tokens=round(rng.uniform(12.0, 55.0), 2),
                deadline_sec=round(rng.uniform(0.8, 3.5), 2),
                f_min=f_min,
                r_score=round(rng.uniform(0.7, 1.0), 3),
            )
            for i in range(n_q)
        ]
        total_w = sum(b.work_tokens for b in bids)
        f_max = round(rng.uniform(25.0, min(total_w * 0.75, 80.0)), 2)

        nash_a = solve_nash_usd_allocation(bids, f_max=f_max, w1=1.0, w2=0.01, w3=2.0)["allocations"]
        eq_a = {b.name: f_max / n_q for b in bids}
        prop_a = {b.name: max(f_min, f_max * (b.work_tokens / total_w)) for b in bids}
        # Re-normalize prop_a if f_min clamped pushed sum above f_max
        if sum(prop_a.values()) > f_max + 1e-6:
            prop_a = {b.name: f_max * (b.work_tokens / total_w) for b in bids}

        rem = f_max - f_min * n_q
        fcfs_a = {}
        for b in bids:
            extra = min(max(0.0, b.work_tokens - f_min), rem)
            fcfs_a[b.name] = f_min + extra
            rem -= extra

        c_n, l_n = _eval_alloc(nash_a, bids)
        c_e, l_e = _eval_alloc(eq_a, bids)
        c_p, l_p = _eval_alloc(prop_a, bids)
        c_f, l_f = _eval_alloc(fcfs_a, bids)

        for k, (c, l) in (("nash", (c_n, l_n)), ("equal", (c_e, l_e)), ("proportional", (c_p, l_p)), ("fcfs", (c_f, l_f))):
            costs[k].append(c)
            lats[k].append(l)

        if c_n < c_e and l_n < l_e:
            beats["equal"] += 1
        if c_n < c_p and l_n < l_p:
            beats["proportional"] += 1
        if c_n < c_f and l_n < l_f:
            beats["fcfs"] += 1

    return {
        "instances": n_instances,
        "seed": seed,
        "metrics": {m: {"cost": _mean_ci95(costs[m]), "lateness": _mean_ci95(lats[m])} for m in methods},
        "fraction_nash_beats_both_cost_and_lateness": {k: round(v / n_instances, 4) for k, v in beats.items()},
    }


def eval_allowlist_and_v5() -> dict:
    load_env_file()
    m120 = _require_env("FRONTIER_MODEL")
    api_key = _require_env("GROQ_API_KEY")
    min_delay_ms = int(os.getenv("MIN_DELAY_MS", "250"))
    rules = load_written_rules()

    def _run_ds(ws_dir: Path, run_llm: bool) -> dict:
        recs = json.loads((ws_dir / "inputs" / "receipts.json").read_text(encoding="utf-8"))["records"]
        gt = json.loads((ws_dir / "ground_truth.json").read_text(encoding="utf-8"))["records"]
        gt_by_id = {r["record_id"]: r for r in gt}
        norms = [normalize_receipt(r) for r in recs]
        det = [n for n in norms if not n["needs_llm"]]
        esc = [n for n in norms if n["needs_llm"]]
        det_preds = {v["record_id"]: (not v["passed"]) for v in verify_receipts(det)}
        conf_wrong = sum(1 for rid, pred in det_preds.items() if pred != gt_by_id[rid]["is_exception"])

        esc_preds = {}
        if run_llm:
            for rec in esc:
                p = (
                    f"{rules}\n\nThis row was escalated by deterministic toolbox/ as ambiguous. "
                    'Classify whether it is an exception. Return JSON {"is_exception": bool}.\n'
                    f"Record: {json.dumps(rec)}"
                )
                esc_preds[rec["record_id"]], _, _ = call_groq_chat(m120, api_key, p, min_delay_ms=min_delay_ms, seed=42)

        merged = {**det_preds, **esc_preds}
        acc = round(sum(1 for g in gt if merged.get(g["record_id"]) == g["is_exception"]) / len(gt), 4) if run_llm else None
        noisy_tot = sum(1 for g in gt if g.get("is_novel_noisy"))
        esc_tp = sum(1 for n in esc if gt_by_id[n["record_id"]].get("is_novel_noisy"))
        missed = Counter(gt_by_id[n["record_id"]]["noise_type"] for n in det if gt_by_id[n["record_id"]].get("is_novel_noisy"))
        return {
            "total": len(recs),
            "escalated": len(esc),
            "escalation_rate": round(len(esc) / len(recs), 4),
            "auto_decided": len(det),
            "confident_wrong_toolbox": conf_wrong,
            "escalation_recall_on_novel": round(esc_tp / noisy_tot, 4) if noisy_tot else None,
            "missed_by_noise_type": dict(missed),
            "final_accuracy": acc,
        }

    v2_tradeoff = _run_ds(Path("workspace/finance-ops-v2"), run_llm=False)
    v4_tradeoff = _run_ds(Path("workspace/finance-ops-v4"), run_llm=False)
    v5_eval = _run_ds(Path("workspace/finance-ops-v5"), run_llm=True)
    return {"v2_allowlist_tradeoff": v2_tradeoff, "v4_allowlist_tradeoff": v4_tradeoff, "v5_holdout": v5_eval}


def main() -> None:
    mc = run_monte_carlo_300()
    ds = eval_allowlist_and_v5()
    out = {**ds, "allocator_300_instances": mc}
    Path("benchmarks/results/last_round_evidence.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
