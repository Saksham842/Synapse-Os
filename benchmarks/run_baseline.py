"""Stage 1 Unthrottled Frontier Baseline Harness on SYNTHETIC_BENCHMARK_100."""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from src.db import init_db

DEFAULT_FRONTIER_MODEL = "gemini-3.1-pro-preview"
DEFAULT_CHEAP_MODEL = "gemini-3-flash-preview"


def _load_env_file(env_path: Path = Path(".env")) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


def evaluate_predictions(preds: dict[str, bool], ground_truth_records: list[dict]) -> dict:
    total = len(ground_truth_records)
    correct = sum(1 for r in ground_truth_records if preds.get(r["record_id"]) == r["is_exception"])
    return {"total": total, "correct": correct, "accuracy": round(correct / total, 4) if total else 0.0}


def _call_gemini_frontier(model: str, api_key: str, prompt: str) -> tuple[bool, int, int]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    body = json.dumps(
        {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    usage = data.get("usageMetadata", {})
    tok_in = int(usage.get("promptTokenCount", 0))
    tok_out = int(usage.get("candidatesTokenCount", 0))
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    parsed = json.loads(text)
    return bool(parsed.get("is_exception", False)), tok_in, tok_out


def run_baseline(
    workspace_dir: Path = Path("workspace/finance-ops"),
    output_path: Path = Path("benchmarks/results/baseline.json"),
    db_path: Path = Path("workspace/finance-ops/synapse.db"),
) -> dict:
    _load_env_file()
    frontier_model = os.getenv("FRONTIER_MODEL", DEFAULT_FRONTIER_MODEL)
    cheap_model = os.getenv("CHEAP_MODEL", DEFAULT_CHEAP_MODEL)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    receipts = json.loads((workspace_dir / "inputs" / "receipts.json").read_text(encoding="utf-8"))["records"]
    gt = json.loads((workspace_dir / "ground_truth.json").read_text(encoding="utf-8"))["records"]

    if not api_key:
        result = {
            "benchmark": "SYNTHETIC_BENCHMARK_100",
            "mode": "unthrottled_frontier_baseline",
            "status": "blocked_missing_api_key",
            "frontier_model": frontier_model,
            "cheap_model": cheap_model,
            "total_records": len(receipts),
            "tokens_in": 0,
            "tokens_out": 0,
            "cost_usd": 0.0,
            "wall_clock_sec": 0.0,
            "accuracy": None,
            "note": "Set GEMINI_API_KEY in .env or environment to execute live unthrottled frontier baseline.",
        }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return result

    t0 = time.perf_counter()
    preds: dict[str, bool] = {}
    total_in = 0
    total_out = 0
    for rec in receipts:
        prompt = (
            "Classify whether this receipt is a Finance-Ops exception (duplicate, >20% spike, "
            "missing PO >= $250, tax delta, or unverified vendor). Return JSON {\"is_exception\": bool}.\n"
            f"Record: {json.dumps(rec)}"
        )
        is_exc, tok_in, tok_out = _call_gemini_frontier(frontier_model, api_key, prompt)
        preds[rec["record_id"]] = is_exc
        total_in += tok_in
        total_out += tok_out

    elapsed = round(time.perf_counter() - t0, 3)
    # Approximate frontier per-1M token pricing ($1.25/1M in, $10.00/1M out)
    cost_usd = round((total_in / 1_000_000) * 1.25 + (total_out / 1_000_000) * 10.00, 6)
    eval_res = evaluate_predictions(preds, gt)

    conn = init_db(db_path)
    conn.execute(
        """
        INSERT INTO agent_runs (task_id, playbook, model_used, autonomy_level, tokens_in, tokens_out, cost_usd, latency_ms)
        VALUES ('BASELINE-100', 'unthrottled_frontier', ?, 'human-assisted', ?, ?, ?, ?)
        """,
        (frontier_model, total_in, total_out, cost_usd, elapsed * 1000.0),
    )
    conn.commit()
    conn.close()

    result = {
        "benchmark": "SYNTHETIC_BENCHMARK_100",
        "mode": "unthrottled_frontier_baseline",
        "status": "completed",
        "frontier_model": frontier_model,
        "cheap_model": cheap_model,
        "total_records": eval_res["total"],
        "correct": eval_res["correct"],
        "accuracy": eval_res["accuracy"],
        "tokens_in": total_in,
        "tokens_out": total_out,
        "cost_usd": cost_usd,
        "wall_clock_sec": elapsed,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, default=Path("workspace/finance-ops"))
    parser.add_argument("--output", type=Path, default=Path("benchmarks/results/baseline.json"))
    args = parser.parse_args()
    print(json.dumps(run_baseline(workspace_dir=args.workspace, output_path=args.output), indent=2))
