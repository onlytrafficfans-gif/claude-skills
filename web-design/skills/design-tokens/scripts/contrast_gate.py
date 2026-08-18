#!/usr/bin/env python3
"""WCAG 2.2 contrast gate for design-token colour pairs.

Contrast is a token-layer property, not a late audit finding. A palette that fails at the
token stage fails on every page that uses it, and by then the fix is a rebrand rather than
an edit. This tool is meant to run in CI against the token file.

Thresholds (WCAG 2.2):
  body       4.5:1  §1.4.3 Contrast (Minimum), text < 24px (or < 18.66px bold)
  large      3.0:1  §1.4.3, text >= 24px (or >= 18.66px bold)
  ui         3.0:1  §1.4.11 Non-text Contrast — controls, focus indicators, meaningful graphics
  body-aaa   7.0:1  §1.4.6 Contrast (Enhanced)

Stdlib only. Exit codes: 0 all pass, 3 one or more FAIL.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

THRESHOLDS = {"body": 4.5, "large": 3.0, "ui": 3.0, "body-aaa": 7.0}
HEX_RX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")


def parse_hex(value: str) -> tuple[int, int, int]:
    m = HEX_RX.match(value.strip())
    if not m:
        raise ValueError(f"not a hex colour: {value!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    """WCAG 2.x relative luminance."""
    channels = []
    for raw in rgb:
        c = raw / 255.0
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = channels
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = relative_luminance(parse_hex(fg)), relative_luminance(parse_hex(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def suggest(fg: str, bg: str, need: float) -> str | None:
    """Walk the foreground toward black or white until the threshold is met."""
    r, g, b = parse_hex(fg)
    bg_lum = relative_luminance(parse_hex(bg))
    target = 255 if bg_lum < 0.5 else 0
    for step in range(1, 101):
        t = step / 100.0
        cand = (
            round(r + (target - r) * t),
            round(g + (target - g) * t),
            round(b + (target - b) * t),
        )
        hexed = "#%02x%02x%02x" % cand
        if contrast_ratio(hexed, bg) >= need:
            return hexed
    return None


def check(pairs: list[dict]) -> dict:
    results = []
    for pair in pairs:
        kind = pair.get("kind", "body")
        need = THRESHOLDS.get(kind, 4.5)
        try:
            ratio = contrast_ratio(pair["fg"], pair["bg"])
        except ValueError as exc:
            results.append({"name": pair.get("name", "?"), "status": "ERROR", "detail": str(exc)})
            continue
        passed = ratio >= need
        row = {
            "name": pair.get("name", f"{pair['fg']} on {pair['bg']}"),
            "fg": pair["fg"],
            "bg": pair["bg"],
            "kind": kind,
            "ratio": round(ratio, 2),
            "required": need,
            "status": "PASS" if passed else "FAIL",
        }
        if not passed:
            fix = suggest(pair["fg"], pair["bg"], need)
            row["suggested_fg"] = fix
            row["detail"] = (
                f"needs {need}:1, got {row['ratio']}:1."
                + (f" Nearest passing foreground: {fix}" if fix else " No adjustment of the foreground alone reaches it — change the background.")
            )
        results.append(row)

    failed = [r for r in results if r["status"] != "PASS"]
    return {
        "verdict": "FAIL" if failed else "PASS",
        "checked": len(results),
        "failed": len(failed),
        "results": results,
    }


def _render(r: dict) -> str:
    out = [f"verdict: {r['verdict']}  ({r['checked'] - r['failed']}/{r['checked']} pass)", ""]
    for row in r["results"]:
        if row["status"] == "ERROR":
            out.append(f"  [ERR ] {row['name']}: {row['detail']}")
            continue
        out.append(f"  [{row['status']:<4}] {row['name']}  {row['ratio']}:1 (need {row['required']}:1, {row['kind']})")
        if row["status"] == "FAIL":
            out.append(f"          {row['detail']}")
    return "\n".join(out)


SAMPLE = [
    {"name": "body text on surface", "fg": "#6b7280", "bg": "#ffffff", "kind": "body"},
    {"name": "heading on surface", "fg": "#111827", "bg": "#ffffff", "kind": "body"},
    {"name": "accent on dark surface", "fg": "#00ff9c", "bg": "#0a0a0a", "kind": "body"},
    {"name": "focus ring on surface", "fg": "#93c5fd", "bg": "#ffffff", "kind": "ui"},
]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pair", action="append", default=[],
                   help="fg,bg[,kind] e.g. '#767676,#ffffff,body'. Repeatable.")
    p.add_argument("--file", help="JSON file: a list of {name, fg, bg, kind} objects.")
    p.add_argument("--sample", action="store_true", help="Check a built-in sample set.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.sample:
        pairs = SAMPLE
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                pairs = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
    elif args.pair:
        pairs = []
        for raw in args.pair:
            parts = [x.strip() for x in raw.split(",")]
            if len(parts) < 2:
                print(f"error: --pair needs at least fg,bg (got {raw!r})", file=sys.stderr)
                return 2
            pairs.append({"fg": parts[0], "bg": parts[1], "kind": parts[2] if len(parts) > 2 else "body"})
    else:
        p.error("one of --pair, --file, or --sample is required")

    r = check(pairs)
    print(json.dumps(r, indent=2) if args.json else _render(r))
    return 3 if r["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
