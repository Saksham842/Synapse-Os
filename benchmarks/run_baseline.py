"""Stage 1 Unthrottled Largest-Groq-Model Baseline Harness on SYNTHETIC_BENCHMARK_100."""

from __future__ import annotations

import argparse
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

from src.db import init_db
from src.paths import DEFAULT_DB, DEFAULT_WORKSPACE

GROQ_CHAT_URL = "https://api.groq.com/openai/v1/chat/completions"


def load_env_file(env_path: Path = Path(".env")) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


def _require_env(name: str) -> str:
    val = os.getenv(name, "").strip()
    if not val:
        raise ValueError(f"Required env var {name} is missing in .env / environment")
    return val


def evaluate_predictions(preds: dict[str, bool], ground_truth_records: list[dict]) -> dict:
    total = len(ground_truth_records)
    correct = sum(1 for r in ground_truth_records if preds.get(r["record_id"]) == r["is_exception"])
    return {"total": total, "correct": correct, "accuracy": round(correct / total, 4) if total else 0.0}


def call_groq_chat(
    model: str,
    api_key: str,
    prompt: str,
    min_delay_ms: int = 250,
    max_retries: int = 8,
    seed: int | None = 42,
) -> tuple[bool, int, int]:
    payload_dict: dict = {
        "model": model,
        "temperature": 0.0,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "user", "content": prompt}],
    }
    if seed is not None:
        payload_dict["seed"] = seed
    body = json.dumps(payload_dict).encode("utf-8")

    backoff = 2.0
    for attempt in range(max_retries + 1):
        req = urllib.request.Request(
            GROQ_CHAT_URL,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "SynapseOS/4.3",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            usage = data.get("usage", {})
            tok_in = int(usage.get("prompt_tokens", 0))
            tok_out = int(usage.get("completion_tokens", 0))
            text = data["choices"][0]["message"]["content"]
            parsed = json.loads(text)
            if min_delay_ms > 0:
                time.sleep(min_delay_ms / 1000.0)
            return bool(parsed.get("is_exception", False)), tok_in, tok_out
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < max_retries:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                wait_sec = float(retry_after) if retry_after else min(backoff, 60.0)
                time.sleep(max(wait_sec, 1.0))
                backoff = min(backoff * 2.0, 60.0)
                continue
            raise
    raise RuntimeError("Exceeded max retries on Groq 429 rate limit")


def compute_list_price_usd(tok_in: int, tok_out: int, price_in_per_m: float, price_out_per_m: float) -> float:
    return round((tok_in / 1_000_000) * price_in_per_m + (tok_out / 1_000_000) * price_out_per_m, 6)


def load_written_rules() -> str:
    pb_rules = Path("playbooks/back_office/expense_reconciler/PLAYBOOK.md").read_text(encoding="utf-8")
    co_rules = Path("workspace/finance-ops/company/rules.md").read_text(encoding="utf-8")
    return f"=== PLAYBOOK RULES ===\n{pb_rules}\n\n=== COMPANY RULES ===\n{co_rules}"


def run_baseline(
    workspace_dir: Path = DEFAULT_WORKSPACE,
    output_path: Path = Path("benchmarks/results/baseline.json"),
    db_path: Path = DEFAULT_DB,
    limit: int | None = None,
) -> dict:
    load_env_file()
    frontier_model = _require_env("FRONTIER_MODEL")
    cheap_model = _require_env("CHEAP_MODEL")
    price_in = float(_require_env("FRONTIER_PRICE_IN_PER_M"))
    price_out = float(_require_env("FRONTIER_PRICE_OUT_PER_M"))
    min_delay_ms = int(os.getenv("MIN_DELAY_MS", "250"))
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    written_rules = load_written_rules()

    gt_payload = json.loads((workspace_dir / "ground_truth.json").read_text(encoding="utf-8"))
    benchmark_label = gt_payload.get("benchmark", "SYNTHETIC_BENCHMARK_100")
    receipts = json.loads((workspace_dir / "inputs" / "receipts.json").read_text(encoding="utf-8"))["records"]
    gt = gt_payload["records"]
    if limit is not None:
        receipts = receipts[:limit]
        gt = gt[:limit]

    if not api_key:
        result = {
            "benchmark": benchmark_label,
            "mode": "unthrottled_largest_groq_baseline",
            "status": "blocked_missing_api_key",
            "frontier_model": frontier_model,
            "cheap_model": cheap_model,
            "total_records": len(receipts),
            "tokens_in": 0,
            "tokens_out": 0,
            "cost_usd_list_price_estimate": 0.0,
            "cost_label": "list-price estimate",
            "wall_clock_sec": 0.0,
            "accuracy": None,
            "note": "Set GROQ_API_KEY in .env or environment to execute live baseline.",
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
            f"{written_rules}\n\n"
            "Apply the exact written rules above to classify whether this receipt is an exception "
            "(is_exception: true/false). Note: fuzzy/OCR vendor aliases of approved vendors without "
            "a rule violation (like split payments under approved PO or verbal ok) are NOT exceptions. "
            'Return JSON {"is_exception": bool}.\n'
            f"Record: {json.dumps(rec)}"
        )
        is_exc, tok_in, tok_out = call_groq_chat(frontier_model, api_key, prompt, min_delay_ms=min_delay_ms)
        preds[rec["record_id"]] = is_exc
        total_in += tok_in
        total_out += tok_out

    elapsed = round(time.perf_counter() - t0, 3)
    cost_usd = compute_list_price_usd(total_in, total_out, price_in, price_out)
    eval_res = evaluate_predictions(preds, gt)

    conn = init_db(db_path)
    conn.execute(
        """
        INSERT INTO agent_runs (task_id, playbook, model_used, autonomy_level, tokens_in, tokens_out, cost_usd, latency_ms)
        VALUES ('BASELINE-GROQ', 'unthrottled_largest_groq', ?, 'human-assisted', ?, ?, ?, ?)
        """,
        (frontier_model, total_in, total_out, cost_usd, elapsed * 1000.0),
    )
    conn.commit()
    conn.close()

    result = {
        "benchmark": benchmark_label,
        "mode": "unthrottled_largest_groq_baseline",
        "status": "completed",
        "frontier_model": frontier_model,
        "cheap_model": cheap_model,
        "total_records": eval_res["total"],
        "correct": eval_res["correct"],
        "accuracy": eval_res["accuracy"],
        "tokens_in": total_in,
        "tokens_out": total_out,
        "cost_usd_list_price_estimate": cost_usd,
        "cost_label": "list-price estimate",
        "wall_clock_sec": elapsed,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE)
    parser.add_argument("--output", type=Path, default=Path("benchmarks/results/baseline.json"))
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()
    print(json.dumps(run_baseline(workspace_dir=args.workspace, output_path=args.output, limit=args.limit), indent=2))
