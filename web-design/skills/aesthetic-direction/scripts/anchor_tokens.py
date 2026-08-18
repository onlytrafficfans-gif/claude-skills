#!/usr/bin/env python3
"""Emit the exact CSS custom-property block for one aesthetic anchor.

Fidelity is the whole point of an anchor: the tokens are not suggestions to interpret,
they are the values to use. This tool prints them as a ready-to-paste :root block, plus
the texture rule and the failure mode, so the anchor cannot quietly drift during
implementation.

Stdlib only. Exit codes: 0 ok, 2 unknown anchor.
"""
from __future__ import annotations

import argparse
import json
import sys

from anchors import ANCHORS, resolve


def as_css(key: str, selector: str = ":root") -> str:
    a = ANCHORS[key]
    lines = [
        f"/* Anchor: {a['title']} — {a['one_liner']} */",
        f"/* Texture: {a['texture']} */",
        f"/* Do not: {a['failure_mode']} */",
        f"{selector} {{",
    ]
    width = max(len(k) for k in a["tokens"])
    for name, value in a["tokens"].items():
        if name == "--grid":
            lines.append(f"  /* grid: {value} */")
            continue
        lines.append(f"  {name.ljust(width)}: {value};")
    lines.append("}")
    return "\n".join(lines)


def as_dict(key: str) -> dict:
    a = ANCHORS[key]
    return {
        "anchor": key,
        "title": a["title"],
        "one_liner": a["one_liner"],
        "best_for": a["best_for"],
        "avoid_when": a["avoid_when"],
        "differentiator": a["differentiator"],
        "texture": a["texture"],
        "failure_mode": a["failure_mode"],
        "tokens": a["tokens"],
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--anchor", help="Anchor name, e.g. swiss, industrial, brutalist, aurora, chaotic, retro-futuristic, organic, lo-fi.")
    p.add_argument("--selector", default=":root", help="CSS selector to emit onto (default :root).")
    p.add_argument("--list", action="store_true", help="List all eight anchors and exit.")
    p.add_argument("--sample", action="store_true", help="Emit the Swiss anchor as an example.")
    p.add_argument("--json", action="store_true", help="Emit JSON instead of CSS.")
    args = p.parse_args(argv)

    if args.list:
        for key, a in ANCHORS.items():
            print(f"{key:<18} {a['title']:<20} {a['one_liner']}")
        return 0

    name = "swiss" if args.sample else args.anchor
    if not name:
        p.error("one of --anchor, --list, or --sample is required")

    key = resolve(name)
    if key is None:
        print(f"error: unknown anchor {name!r}. Run --list to see the eight.", file=sys.stderr)
        return 2

    print(json.dumps(as_dict(key), indent=2) if args.json else as_css(key, args.selector))
    return 0


if __name__ == "__main__":
    sys.exit(main())
