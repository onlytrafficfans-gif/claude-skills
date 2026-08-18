#!/usr/bin/env python3
"""Assess Core Web Vitals against Google's thresholds and name the dominant fix.

Thresholds are evaluated at the **75th percentile of real users** — not a lab run, not the
median. A site whose median LCP is 1.8s and whose p75 is 3.4s is failing, and only field
data shows that.

  LCP  Largest Contentful Paint  good <= 2.5s   poor > 4.0s
  INP  Interaction to Next Paint good <= 200ms  poor > 500ms
  CLS  Cumulative Layout Shift   good <= 0.10   poor > 0.25
  TTFB Time to First Byte        good <= 0.8s   poor > 1.8s   (diagnostic, not a Core vital)
  FCP  First Contentful Paint    good <= 1.8s   poor > 3.0s   (diagnostic)

Stdlib only. Exit codes: 0 all good, 3 any metric outside 'good'.
"""
from __future__ import annotations

import argparse
import json
import sys

METRICS = {
    "lcp": {
        "label": "Largest Contentful Paint",
        "unit": "s", "good": 2.5, "poor": 4.0,
        "measures": "How long until the main content is visibly rendered.",
        "causes": [
            "Slow server response (check TTFB first — it is a component of LCP)",
            "Render-blocking CSS or synchronous JS in <head>",
            "The LCP image not preloaded, or lazy-loaded (never lazy-load the LCP image)",
            "Unoptimised hero image: wrong format, no responsive srcset, no dimensions",
            "Client-side rendering delaying the largest element until after hydration",
        ],
        "first_move": "Identify the actual LCP element in DevTools, then preload it and remove "
                      "everything render-blocking ahead of it.",
    },
    "inp": {
        "label": "Interaction to Next Paint",
        "unit": "ms", "good": 200.0, "poor": 500.0,
        "measures": "Worst-case latency from a user interaction to the next visual update.",
        "causes": [
            "Long tasks blocking the main thread (> 50ms)",
            "Expensive event handlers running synchronously",
            "Large React/Vue re-renders on input",
            "Third-party scripts (tag managers, chat widgets, analytics)",
            "Hydration competing with the user's first interaction",
        ],
        "first_move": "Find the long tasks in the Performance panel, break them up with "
                      "scheduler.yield() or setTimeout, and defer third-party scripts.",
    },
    "cls": {
        "label": "Cumulative Layout Shift",
        "unit": "", "good": 0.1, "poor": 0.25,
        "measures": "How much visible content moves unexpectedly during the page's life.",
        "causes": [
            "Images and video without width/height or aspect-ratio",
            "Ads, embeds, and iframes with no reserved space",
            "Web fonts swapping with mismatched metrics (FOUT shift)",
            "Content injected above existing content (banners, consent bars)",
            "Animating layout properties instead of transform",
        ],
        "first_move": "Set explicit width/height (or aspect-ratio) on every image and embed, "
                      "and reserve space for anything injected.",
    },
    "ttfb": {
        "label": "Time to First Byte",
        "unit": "s", "good": 0.8, "poor": 1.8,
        "measures": "Server responsiveness. A diagnostic for LCP, not a Core Web Vital.",
        "causes": ["Slow origin or database queries", "No CDN or edge caching",
                   "Redirect chains", "Cold serverless starts"],
        "first_move": "Cache at the edge. TTFB is a floor under LCP — no front-end work "
                      "gets below it.",
    },
    "fcp": {
        "label": "First Contentful Paint",
        "unit": "s", "good": 1.8, "poor": 3.0,
        "measures": "When the first content appears. A diagnostic for LCP.",
        "causes": ["Render-blocking resources", "Slow TTFB", "Blocking font loads"],
        "first_move": "Inline critical CSS and defer the rest.",
    },
}


def rate(metric: str, value: float) -> str:
    m = METRICS[metric]
    if value <= m["good"]:
        return "GOOD"
    if value <= m["poor"]:
        return "NEEDS-IMPROVEMENT"
    return "POOR"


def assess(measurements: dict[str, float]) -> dict:
    rows, failing = [], []
    for key, value in measurements.items():
        if key not in METRICS:
            continue
        m = METRICS[key]
        status = rate(key, value)
        row = {
            "metric": key.upper(), "label": m["label"], "value": value, "unit": m["unit"],
            "good_threshold": m["good"], "poor_threshold": m["poor"], "status": status,
            "measures": m["measures"],
            "core_web_vital": key in {"lcp", "inp", "cls"},
        }
        if status != "GOOD":
            row["likely_causes"] = m["causes"]
            row["first_move"] = m["first_move"]
            failing.append(row)
        rows.append(row)

    core_failing = [r for r in failing if r["core_web_vital"]]
    if not rows:
        verdict = "NO DATA — supply at least one metric"
    elif core_failing:
        verdict = f"FAILING — {len(core_failing)} Core Web Vital(s) outside 'good' at p75"
    elif failing:
        verdict = "CORE VITALS PASS — diagnostics show headroom"
    else:
        verdict = "PASS — all supplied metrics in the 'good' band"

    return {"verdict": verdict, "assessed": len(rows), "failing": len(failing),
            "results": rows,
            "priority": core_failing[0]["metric"] if core_failing else None}


def _render(r: dict) -> str:
    out = [f"verdict: {r['verdict']}"]
    if r["priority"]:
        out.append(f"start with: {r['priority']}")
    out.append("")
    for row in r["results"]:
        tag = "CWV" if row["core_web_vital"] else "diag"
        out.append(f"  [{row['status']:<18}] {row['metric']:<5} {row['value']}{row['unit']:<3} "
                   f"(good <= {row['good_threshold']}{row['unit']}) [{tag}]")
        if "first_move" in row:
            out.append(f"      {row['measures']}")
            out.append(f"      first move: {row['first_move']}")
            for cause in row["likely_causes"]:
                out.append(f"        - {cause}")
    return "\n".join(out)


SAMPLE = {"lcp": 3.4, "inp": 145.0, "cls": 0.28, "ttfb": 0.6}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for key in METRICS:
        p.add_argument(f"--{key}", type=float, help=f"{METRICS[key]['label']} at p75.")
    p.add_argument("--file", help="JSON file of {metric: value} at p75.")
    p.add_argument("--sample", action="store_true", help="Assess a built-in sample.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.sample:
        data = SAMPLE
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                data = {k.lower(): float(v) for k, v in json.load(fh).items()}
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    else:
        data = {k: getattr(args, k) for k in METRICS if getattr(args, k) is not None}
        if not data:
            p.error("supply at least one metric (e.g. --lcp 3.4), or --file / --sample")

    r = assess(data)
    print(json.dumps(r, indent=2) if args.json else _render(r))
    return 3 if r["failing"] else 0


if __name__ == "__main__":
    sys.exit(main())
