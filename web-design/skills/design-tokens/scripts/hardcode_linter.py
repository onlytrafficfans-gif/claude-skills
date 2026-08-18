#!/usr/bin/env python3
"""Find raw values in source where a design token belongs.

A token layer only pays off if it is actually used. One hardcoded `#3b82f6` is harmless;
two hundred of them mean the token file is documentation rather than infrastructure, and
the next theme change is a find-and-replace across the codebase.

Detects: raw hex and rgb() colours, magic pixel spacing, magic transition durations, raw
z-index values, and direct use of a CSS framework's default palette ramp.

Ignores values that are legitimately raw: 0, 1px hairlines, 100%/100vh, and anything on a
line carrying an allow marker.

Stdlib only. Exit codes: 0 under budget, 5 over budget with --max-violations.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

EXTS = {".css", ".scss", ".sass", ".less", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro", ".html"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "out", "vendor", "__pycache__", ".venv", "coverage"}
ALLOW = re.compile(r"(tokens?:\s*allow|design-tokens:\s*allow|eslint-disable|stylelint-disable)", re.I)

# Lines that DEFINE tokens are where raw values belong.
DEFINITION = re.compile(r"^\s*(--[a-z0-9-]+\s*:|\$[a-z0-9-]+\s*:|@[a-z0-9-]+\s*:)", re.I)

RULES = [
    ("raw-color-hex", "color",
     re.compile(r"(?<![\w#])#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b"),
     "Raw hex colour. Reference a semantic token (var(--text-body)) so theming is one edit."),

    ("raw-color-func", "color",
     re.compile(r"\b(rgba?|hsla?)\(\s*\d"),
     "Raw colour function. Move the value into the primitive tier and alias it."),

    ("framework-palette", "color",
     re.compile(r"\b(bg|text|border|ring|from|to|via|fill|stroke)-(slate|gray|grey|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-(50|[1-9]00|950)\b"),
     "Framework default palette used directly. Map it to a semantic token in the theme config."),

    ("magic-spacing", "spacing",
     re.compile(r":\s*(?!0)(\d{2,3})px\b"),
     "Magic pixel spacing. Use a spacing-scale token; ad-hoc values are how rhythm dies."),

    ("magic-duration", "motion",
     re.compile(r"(transition|animation)[^;{}]*?\b\d{2,4}ms\b"),
     "Magic duration. Motion tokens keep timing consistent — see the web-motion skill."),

    ("magic-zindex", "layering",
     re.compile(r"z-index\s*:\s*(?!0\b|1\b|auto)\d+"),
     "Raw z-index. A layering token scale prevents the 9999 arms race."),
]

BENIGN_PX = {"100px"}


def scan_text(text: str, path: str = "<input>") -> list[dict]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        if ALLOW.search(line):
            continue
        is_definition = bool(DEFINITION.match(line))
        for name, category, rx, fix in RULES:
            if is_definition and category in {"color", "spacing", "motion", "layering"}:
                # A token definition line is exactly where raw values are supposed to live.
                continue
            m = rx.search(line)
            if not m:
                continue
            if name == "magic-spacing" and m.group(0).strip(": ") in BENIGN_PX:
                continue
            findings.append(
                {"file": path, "line": lineno, "rule": name, "category": category,
                 "match": m.group(0).strip()[:60], "fix": fix}
            )
    return findings


def scan_path(root: str) -> list[dict]:
    findings = []
    if os.path.isfile(root):
        targets = [root]
    else:
        targets = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            targets += [os.path.join(dirpath, f) for f in filenames
                        if os.path.splitext(f)[1].lower() in EXTS]
    for path in targets:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                findings += scan_text(fh.read(), path)
        except OSError:
            continue
    return findings


def summarize(findings: list[dict], budget: int | None) -> dict:
    by_cat: dict[str, int] = {}
    by_rule: dict[str, int] = {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1
        by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1
    over = budget is not None and len(findings) > budget
    if not findings:
        verdict = "TOKENISED — no raw values outside token definitions"
    elif over:
        verdict = f"OVER BUDGET — {len(findings)} violations, budget {budget}"
    else:
        verdict = f"{len(findings)} violations (within budget)" if budget is not None else f"{len(findings)} violations"
    return {"verdict": verdict, "total": len(findings), "budget": budget,
            "over_budget": over, "by_category": by_cat, "by_rule": by_rule,
            "findings": findings}


def _render(r: dict, limit: int) -> str:
    out = [f"verdict: {r['verdict']}"]
    if r["by_rule"]:
        out.append("by rule: " + ", ".join(f"{k}={v}" for k, v in sorted(r["by_rule"].items())))
        out.append("")
        seen = set()
        for f in r["findings"][:limit]:
            out.append(f"  {f['file']}:{f['line']}  {f['rule']}  ->  {f['match']}")
            if f["rule"] not in seen:
                out.append(f"      fix: {f['fix']}")
                seen.add(f["rule"])
        if len(r["findings"]) > limit:
            out.append(f"  ... and {len(r['findings']) - limit} more (raise --limit to see them)")
    return "\n".join(out)


SAMPLE = """.card {
  --card-bg: #ffffff;            /* definition: fine */
  background: #f3f4f6;
  color: rgba(17, 24, 39, 0.8);
  padding: 24px;
  transition: opacity 240ms ease;
  z-index: 9999;
}
.badge { background: var(--accent); }
<div class="bg-slate-100 text-blue-600" />
.legacy { color: #abcdef; } /* tokens: allow */
"""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--path", help="File or directory to scan.")
    p.add_argument("--sample", action="store_true", help="Scan a built-in sample.")
    p.add_argument("--max-violations", type=int, default=None,
                   help="Budget. Exit 5 when exceeded — use this as the CI gate.")
    p.add_argument("--limit", type=int, default=40, help="Max findings to print (default 40).")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.sample:
        findings = scan_text(SAMPLE, "<sample>")
    elif args.path:
        if not os.path.exists(args.path):
            print(f"error: no such path {args.path!r}", file=sys.stderr)
            return 2
        findings = scan_path(args.path)
    else:
        p.error("one of --path or --sample is required")

    r = summarize(findings, args.max_violations)
    print(json.dumps(r, indent=2) if args.json else _render(r, args.limit))
    return 5 if r["over_budget"] else 0


if __name__ == "__main__":
    sys.exit(main())
