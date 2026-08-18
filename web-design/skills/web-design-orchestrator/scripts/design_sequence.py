#!/usr/bin/env python3
"""Order web-design lanes by dependency and flag out-of-order work.

The five lanes are not peers — each inherits decisions from the one above it:

    aesthetic-direction  (what it looks like)
        -> design-tokens (that look, encoded as named values)
            -> component-spec (those values, applied to one element)
                -> web-motion (how those elements move)
                    -> core-web-vitals (what that costs the user)

Working downstream of an undecided upstream lane is the single most common
source of rework: components get rebuilt when the palette changes, motion gets
deleted when the perf budget lands. This tool makes that visible before you
start rather than after.

Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import sys

ORDER = [
    ("aesthetic-direction", "Commit to one visual anchor. Everything below inherits it."),
    ("design-tokens", "Encode the anchor as DTCG tiers with a contrast gate."),
    ("component-spec", "Spec anatomy, states, and the a11y contract against those tokens."),
    ("web-motion", "Choose motion that serves the anchor, inside a jank budget."),
    ("core-web-vitals", "Set field-metric budgets and pay down what the layers above cost."),
]
INDEX = {name: i for i, (name, _) in enumerate(ORDER)}
ALIASES = {
    "aesthetic": "aesthetic-direction", "look": "aesthetic-direction", "style": "aesthetic-direction",
    "tokens": "design-tokens", "token": "design-tokens", "theme": "design-tokens",
    "component": "component-spec", "components": "component-spec",
    "motion": "web-motion", "animation": "web-motion",
    "vitals": "core-web-vitals", "perf": "core-web-vitals", "performance": "core-web-vitals",
}


def normalize(name: str) -> str | None:
    key = name.strip().lower()
    return key if key in INDEX else ALIASES.get(key)


def plan(requested: list[str], decided: list[str]) -> dict:
    unknown = [r for r in requested if normalize(r) is None]
    lanes = sorted({normalize(r) for r in requested if normalize(r)}, key=lambda n: INDEX[n])
    settled = {normalize(d) for d in decided if normalize(d)}

    warnings = []
    for lane in lanes:
        missing = [
            name for name, _ in ORDER[: INDEX[lane]]
            if name not in settled and name not in lanes
        ]
        if missing:
            warnings.append(
                {
                    "lane": lane,
                    "undecided_upstream": missing,
                    "risk": (
                        f"{lane} will need rework if {missing[0]} changes later. "
                        f"Either settle {missing[0]} first or write down the assumption you are making."
                    ),
                }
            )

    steps = [
        {"order": i + 1, "skill": name, "goal": goal, "already_decided": name in settled}
        for i, (name, goal) in enumerate(ORDER)
        if name in lanes or name in settled
    ]
    return {
        "sequence": steps,
        "warnings": warnings,
        "unknown_lanes": unknown,
        "verdict": "CLEAN" if not warnings and not unknown else "REORDER-OR-ASSUME",
    }


def _render(result: dict) -> str:
    out = [f"verdict: {result['verdict']}", "", "sequence:"]
    for step in result["sequence"]:
        mark = "[done]" if step["already_decided"] else "[todo]"
        out.append(f"  {step['order']}. {mark} {step['skill']}")
        out.append(f"        {step['goal']}")
    if result["unknown_lanes"]:
        out += ["", f"unknown lanes (ignored): {', '.join(result['unknown_lanes'])}"]
    if result["warnings"]:
        out.append("")
        out.append("warnings:")
        for w in result["warnings"]:
            out.append(f"  ! {w['lane']}: upstream undecided -> {', '.join(w['undecided_upstream'])}")
            out.append(f"    {w['risk']}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--want", default="", help="Comma-separated lanes you intend to work on.")
    p.add_argument("--decided", default="", help="Comma-separated lanes already settled.")
    p.add_argument("--sample", action="store_true", help="Run a built-in example.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.sample:
        want, decided = ["component-spec", "motion"], []
    else:
        if not args.want:
            p.error("--want is required (or use --sample)")
        want = [w for w in args.want.split(",") if w.strip()]
        decided = [d for d in args.decided.split(",") if d.strip()]

    result = plan(want, decided)
    print(json.dumps(result, indent=2) if args.json else _render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
