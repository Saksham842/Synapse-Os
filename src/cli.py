"""SynapseOS CLI: `synapse status --morning` 7:00 AM Morning Digest & Executive Brief."""

from __future__ import annotations

import argparse

from src.api.server import build_digest


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="synapse")
    sub = parser.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("status")
    st.add_argument("--morning", action="store_true", help="Print 7:00 AM Morning Digest")

    args = parser.parse_args(argv)
    if args.cmd == "status" and args.morning:
        d = build_digest()
        print(f"=== SynapseOS {d['digest_time']} Morning Digest ({d['benchmark_label']}) ===")
        print(f"1. What came in:     {d['what_came_in']} receipts")
        print(f"2. What went out:    {d['what_went_out']['expense_matched']} expense / {d['what_went_out']['bank_matched']} bank matched")
        offices = d.get("live_offices", {})
        so_n = offices.get("sales_ops", {}).get("auto_decided", 0)
        mk_n = offices.get("marketing_ops", {}).get("auto_decided", 0)
        print(f"   Live Offices (3): Back Office ({d['what_went_out']['bank_matched']} matched) | Sales Ops ({so_n} qualified) | Marketing ({mk_n} audited)")
        print(f"3. What needs yes:   {d['what_needs_your_yes']} pending approvals (USD saved: ${d['usd_saved_vs_baseline']:.4f})")
        print(f"Monday Exec Brief:   {d['monday_executive_brief']}")


if __name__ == "__main__":
    main()
