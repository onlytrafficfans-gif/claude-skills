#!/usr/bin/env python3
"""Derive a page-weight budget from an LCP target and a connection profile.

A performance budget stated in seconds is not actionable to the person adding a library.
A budget stated in kilobytes is. This converts one into the other.

Method: subtract server time (TTFB) and browser processing from the LCP target, leaving a
transfer window; multiply by effective throughput. JavaScript is charged extra because
bytes of JS cost parse, compile and execute time on top of transfer — roughly 3x their
transfer cost on a mid-range mobile CPU.

These are planning figures, not a simulator. Verify against WebPageTest or field data.

Stdlib only. Exit codes: 0 within budget, 3 over budget when --actual-* are supplied.
"""
from __future__ import annotations

import argparse
import json
import sys

# Effective throughput (KB/s) and typical server round-trip overhead (s).
PROFILES = {
    "slow-3g": {"kbps": 50, "ttfb": 1.2, "cpu": 6.0, "note": "400kbps / 400ms RTT. Emerging-market baseline."},
    "regular-3g": {"kbps": 100, "ttfb": 0.9, "cpu": 4.0, "note": "1.6Mbps / 300ms RTT. Lighthouse's old default."},
    "slow-4g": {"kbps": 200, "ttfb": 0.7, "cpu": 4.0, "note": "Lighthouse mobile default. The right planning target."},
    "fast-4g": {"kbps": 500, "ttfb": 0.5, "cpu": 2.0, "note": "Good mobile coverage."},
    "cable": {"kbps": 1500, "ttfb": 0.3, "cpu": 1.0, "note": "Desktop broadband. Do NOT plan against this."},
}

# Share of the transfer budget per asset class (must sum to 1.0).
ALLOCATION = {
    "html": 0.05,
    "css": 0.10,
    "js": 0.30,
    "images": 0.40,
    "fonts": 0.10,
    "other": 0.05,
}
JS_COST_MULTIPLIER = 3.0  # transfer + parse/compile/execute on a mid-range mobile CPU


def budget(lcp_target: float, profile: str) -> dict:
    p = PROFILES[profile]
    render_overhead = 0.25 * p["cpu"] / 4.0 + 0.25   # browser work before/around paint
    transfer_window = lcp_target - p["ttfb"] - render_overhead

    if transfer_window <= 0:
        return {
            "feasible": False,
            "profile": profile,
            "lcp_target_s": lcp_target,
            "reason": (
                f"TTFB ({p['ttfb']}s) plus render overhead ({render_overhead:.2f}s) already exceeds the "
                f"{lcp_target}s target on {profile}. No amount of front-end work fixes this — reduce TTFB "
                "(edge caching, faster origin) or raise the target."
            ),
        }

    total_kb = transfer_window * p["kbps"]
    # JS is charged at its multiplier, so its byte allowance shrinks accordingly.
    per_class = {}
    for name, share in ALLOCATION.items():
        raw = total_kb * share
        per_class[name] = round(raw / JS_COST_MULTIPLIER if name == "js" else raw, 1)

    return {
        "feasible": True,
        "profile": profile,
        "profile_note": p["note"],
        "lcp_target_s": lcp_target,
        "assumed_ttfb_s": p["ttfb"],
        "render_overhead_s": round(render_overhead, 2),
        "transfer_window_s": round(transfer_window, 2),
        "throughput_kbps": p["kbps"],
        "total_transfer_kb": round(total_kb, 1),
        "budget_kb": per_class,
        "js_note": f"JS allowance divided by {JS_COST_MULTIPLIER}x to account for parse/compile/execute.",
    }


def compare(b: dict, actual: dict[str, float]) -> dict:
    rows, over = [], 0
    for name, allowed in b["budget_kb"].items():
        got = actual.get(name)
        if got is None:
            continue
        delta = round(got - allowed, 1)
        status = "OVER" if delta > 0 else "OK"
        if status == "OVER":
            over += 1
        rows.append({"class": name, "budget_kb": allowed, "actual_kb": got,
                     "delta_kb": delta, "status": status})
    return {"over_budget_classes": over, "comparison": rows}


def _render(b: dict, cmp: dict | None) -> str:
    if not b["feasible"]:
        return f"verdict: INFEASIBLE\n\n{b['reason']}"
    out = [
        f"profile        : {b['profile']} — {b['profile_note']}",
        f"LCP target     : {b['lcp_target_s']}s",
        f"  - TTFB       : {b['assumed_ttfb_s']}s",
        f"  - render     : {b['render_overhead_s']}s",
        f"  = transfer   : {b['transfer_window_s']}s at {b['throughput_kbps']}KB/s",
        f"total budget   : {b['total_transfer_kb']} KB",
        "",
        "per asset class (KB):",
    ]
    for name, kb in b["budget_kb"].items():
        out.append(f"  {name:<8} {kb:>8}")
    out.append("")
    out.append(f"note: {b['js_note']}")
    if cmp:
        out += ["", "against actual:"]
        for row in cmp["comparison"]:
            sign = "+" if row["delta_kb"] > 0 else ""
            out.append(f"  [{row['status']:<4}] {row['class']:<8} {row['actual_kb']:>8} KB "
                       f"vs {row['budget_kb']:>8} KB  ({sign}{row['delta_kb']} KB)")
        out.append("")
        out.append(f"verdict: {'OVER BUDGET' if cmp['over_budget_classes'] else 'WITHIN BUDGET'}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--lcp-target", type=float, default=2.5, help="LCP target in seconds (default 2.5).")
    p.add_argument("--profile", default="slow-4g", choices=sorted(PROFILES), help="Connection profile.")
    for name in ALLOCATION:
        p.add_argument(f"--actual-{name}", type=float, help=f"Measured {name} weight in KB.")
    p.add_argument("--list-profiles", action="store_true", help="List profiles and exit.")
    p.add_argument("--sample", action="store_true", help="Run a sample with measured values.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.list_profiles:
        for name, cfg in PROFILES.items():
            print(f"{name:<12} {cfg['kbps']:>5}KB/s  ttfb {cfg['ttfb']}s  cpu x{cfg['cpu']}  {cfg['note']}")
        return 0

    b = budget(args.lcp_target, args.profile)
    if args.sample:
        actual = {"html": 18.0, "css": 62.0, "js": 340.0, "images": 210.0, "fonts": 95.0}
    else:
        actual = {n: getattr(args, f"actual_{n}") for n in ALLOCATION
                  if getattr(args, f"actual_{n}") is not None}

    cmp = compare(b, actual) if (actual and b["feasible"]) else None
    if args.json:
        print(json.dumps({**b, **(cmp or {})}, indent=2))
    else:
        print(_render(b, cmp))

    if not b["feasible"]:
        return 3
    return 3 if cmp and cmp["over_budget_classes"] else 0


if __name__ == "__main__":
    sys.exit(main())
