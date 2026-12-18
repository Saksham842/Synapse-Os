import json
from collections import Counter
from pathlib import Path
from benchmarks.run_baseline import _require_env, call_groq_chat, load_env_file, load_written_rules
from src.paths import ensure_toolbox_paths

ensure_toolbox_paths()
from parse_normalize import normalize_receipt
from verify_done_means import verify_receipts

load_env_file()
m120, api_key = _require_env("FRONTIER_MODEL"), _require_env("GROQ_API_KEY")
rules = load_written_rules()
v4_recs = json.loads(Path("workspace/finance-ops-v4/inputs/receipts.json").read_text(encoding="utf-8"))["records"]
v4_gt = {r["record_id"]: r for r in json.loads(Path("workspace/finance-ops-v4/ground_truth.json").read_text(encoding="utf-8"))["records"]}

norms = [normalize_receipt(r) for r in v4_recs]
det_rows = [n for n in norms if not n["needs_llm"]]
esc_rows = [n for n in norms if n["needs_llm"]]
det_preds = {v["record_id"]: (not v["passed"]) for v in verify_receipts(det_rows)}
esc_preds = {}
for rec in esc_rows:
    p = (
        f"{rules}\n\nThis row was escalated by deterministic toolbox/ as ambiguous. "
        'Classify whether it is an exception. Return JSON {"is_exception": bool}.\n'
        f"Record: {json.dumps(rec)}"
    )
    esc_preds[rec["record_id"]], _, _ = call_groq_chat(m120, api_key, p, min_delay_ms=250, seed=42)

merged = {**det_preds, **esc_preds}
by_type_tb, by_type_llm = Counter(), Counter()
tb_wrong, llm_wrong = 0, 0
for rid, g in v4_gt.items():
    if merged[rid] != g["is_exception"]:
        if rid in det_preds:
            tb_wrong += 1
            by_type_tb[g["noise_type"]] += 1
        else:
            llm_wrong += 1
            by_type_llm[g["noise_type"]] += 1

out = {
    "total_wrong": tb_wrong + llm_wrong,
    "confident_wrong_toolbox": tb_wrong,
    "llm_errors": llm_wrong,
    "toolbox_wrong_by_type": dict(by_type_tb),
    "llm_wrong_by_type": dict(by_type_llm),
}
Path("benchmarks/results/v4_error_breakdown.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
