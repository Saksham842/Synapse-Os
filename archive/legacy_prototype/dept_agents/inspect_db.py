import os
import sys
import asyncio
import sqlite3

workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
backend_dir = os.path.join(workspace_dir, "synapseos-mvp", "backend")
sys.path.insert(0, workspace_dir)
sys.path.insert(0, backend_dir)

from dept_agents.coalition import run_coalition_round
from dept_agents.history import DEFAULT_DB_PATH

# 1. Run live coalition round into dept_agents/history.db
res = asyncio.run(run_coalition_round(F_max=48.0, db_path=DEFAULT_DB_PATH))
print(f"Executed round: {res['round_id']} | Total tokens: {res['total_tokens_used']} | Solver: {res['solver_method']}")

# 2. Inspect SQLite DB contents
conn = sqlite3.connect(DEFAULT_DB_PATH)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("\n" + "=" * 95)
print(" " * 30 + "REAL SQLITE ROWS IN dept_agents/history.db")
print("=" * 95)
print(f"{'Department':<14} | {'V':<5} | {'W':<5} | {'D':<5} | {'f_i Granted':<12} | {'Mode':<6} | {'Tokens':<7} | {'Reputation After':<16}")
print("-" * 95)

cur.execute("SELECT round_id, department, bid_V, bid_W, bid_D, f_i_granted, mode, tokens_actual, reputation_after FROM rounds WHERE round_id = ? ORDER BY id ASC", (res["round_id"],))
for r in cur.fetchall():
    print(f"{r['department']:<14} | {r['bid_V']:<5.1f} | {r['bid_W']:<5.1f} | {r['bid_D']:<5.1f} | {r['f_i_granted']:<12.3f} | {r['mode']:<6} | {r['tokens_actual']:<7} | {r['reputation_after']:<16.4f}")

print("\n" + "=" * 95)
print(" " * 25 + "REAL WORKER OUTPUTS IN dept_agents/history.db (SAMPLE)")
print("=" * 95)

# Inspect sample worker outputs across different departments
sample_workers = [
    ("Operations", "Compute Balancer"),
    ("Back Office", "Compliance Auditor"),
    ("Customer", "Sentiment Radar"),
    ("Deals", "Term Sheet Analyzer"),
    ("Sales", "Pipeline Scorer"),
]

for dept, worker in sample_workers:
    cur.execute("SELECT output_text, tokens FROM worker_outputs WHERE round_id = ? AND department = ? AND worker_name = ?", (res["round_id"], dept, worker))
    row = cur.fetchone()
    if row:
        print(f"[{dept} -> {worker}] ({row['tokens']} tokens):")
        print(row['output_text'])
        print("-" * 95)

conn.close()
