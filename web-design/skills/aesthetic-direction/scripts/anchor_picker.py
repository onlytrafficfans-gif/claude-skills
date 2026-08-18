#!/usr/bin/env python3
"""Recommend exactly one aesthetic anchor for a brief — and refuse to hybridise.

Scores the brief against the eight anchors on audience fit, domain fit, and explicit
style language, then returns ONE recommendation with the runner-up named as the
rejected alternative. Hybrids are refused by design: a page that is part Swiss and part
Brutalist reads as neither.

Stdlib only. Exit codes: 0 = a clear anchor, 4 = tie (ask the user, do not blend).
"""
from __future__ import annotations

import argparse
import json
import re
import sys

from anchors import ANCHORS

SIGNALS: dict[str, dict[str, list[str]]] = {
    "swiss": {
        "strong": ["swiss", "grid system", "editorial", "documentation", "typographic", "restrained", "institutional"],
        "weak": ["clean", "minimal", "calm", "credible", "b2b", "enterprise", "docs", "whitespace", "helvetica"],
    },
    "industrial": {
        "strong": ["developer tool", "terminal", "monospace", "observability", "dashboard", "cli", "devtool"],
        "weak": ["technical", "engineer", "data", "dense", "logs", "metrics", "dark mode", "api"],
    },
    "brutalist": {
        "strong": ["brutalist", "loud", "in your face", "raw", "anti-design", "portfolio"],
        "weak": ["bold", "memorable", "stand out", "launch", "attention", "punchy", "unconventional"],
    },
    "aurora": {
        "strong": ["aurora", "gradient", "ai product", "category creation", "futuristic", "premium dark"],
        "weak": ["modern", "sleek", "glow", "launch", "saas", "ai", "hero", "immersive"],
    },
    "chaotic": {
        "strong": ["maximalist", "chaotic", "zine", "collage", "clashing", "music", "festival"],
        "weak": ["fun", "playful", "youth", "energetic", "fashion", "event", "pattern", "sticker"],
    },
    "retro_futuristic": {
        "strong": ["retro", "cyberpunk", "synthwave", "neon", "y2k", "vaporwave", "arcade", "crt"],
        "weak": ["game", "gaming", "crypto", "nostalgia", "80s", "90s", "hardware", "sci-fi"],
    },
    "organic": {
        "strong": ["organic", "wellness", "sustainab", "artisan", "craft", "earthy", "botanical"],
        "weak": ["warm", "natural", "calm", "food", "health", "slow", "human", "soft", "serif"],
    },
    "lofi": {
        "strong": ["lo-fi", "lofi", "risograph", "halftone", "photocopy", "zine", "indie", "diy"],
        "weak": ["scrappy", "handmade", "community", "anti-corporate", "print", "paper", "newsletter"],
    },
}


def _hits(text: str, terms: list[str]) -> list[str]:
    return [t for t in terms if t in text]


def pick(brief: str, exclude: list[str] | None = None) -> dict:
    text = re.sub(r"\s+", " ", brief.lower())
    excluded = {e.strip().lower() for e in (exclude or [])}
    rows = []
    for key, sig in SIGNALS.items():
        if key in excluded:
            continue
        strong, weak = _hits(text, sig["strong"]), _hits(text, sig["weak"])
        rows.append(
            {
                "anchor": key,
                "title": ANCHORS[key]["title"],
                "score": 3 * len(strong) + len(weak),
                "strong_signals": strong,
                "weak_signals": weak,
                "one_liner": ANCHORS[key]["one_liner"],
            }
        )
    rows.sort(key=lambda r: (-r["score"], r["anchor"]))
    winner, runner_up = rows[0], rows[1]

    if winner["score"] == 0:
        verdict = "ASK"
        note = (
            "No style signal in the brief. Do not guess — show the user the eight anchors "
            "and ask which one they are willing to commit to. Recommend Swiss as the "
            "safe default only if they refuse to choose."
        )
    elif winner["score"] == runner_up["score"]:
        verdict = "ASK"
        note = (
            f"Tie between {winner['title']} and {runner_up['title']}. These do NOT blend. "
            f"Ask the user to pick one — recommend {winner['title']} ({winner['one_liner']})."
        )
    else:
        verdict = "COMMIT"
        note = (
            f"Commit to {winner['title']}. Rejected: {runner_up['title']} — name this out loud "
            f"so the user can push back before any code is written."
        )

    detail = ANCHORS[winner["anchor"]]
    return {
        "verdict": verdict,
        "anchor": winner["anchor"] if verdict == "COMMIT" else None,
        "recommended": winner["anchor"],
        "recommended_title": winner["title"],
        "rejected": runner_up["anchor"],
        "note": note,
        "differentiator": detail["differentiator"],
        "failure_mode": detail["failure_mode"],
        "avoid_when": detail["avoid_when"],
        "ranking": rows,
    }


def _render(r: dict) -> str:
    out = [
        f"verdict      : {r['verdict']}",
        f"anchor       : {r['recommended_title']} ({r['recommended']})",
        f"rejected     : {r['rejected']}",
        "",
        f"note         : {r['note']}",
        "",
        f"differentiator: {r['differentiator']}",
        f"failure mode  : {r['failure_mode']}",
        f"avoid when    : {r['avoid_when']}",
        "",
        "ranking:",
    ]
    for row in r["ranking"]:
        out.append(f"  {row['score']:>3}  {row['title']}")
        if row["strong_signals"]:
            out.append(f"        strong: {', '.join(row['strong_signals'])}")
    return "\n".join(out)


SAMPLE = (
    "Marketing site for an observability platform aimed at backend engineers. It should feel "
    "technical and dense, dark mode by default, with real metrics on the page. It must not look "
    "like another gradient SaaS template."
)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--brief", help="The design brief.")
    p.add_argument("--file", help="Read the brief from a file.")
    p.add_argument("--exclude", default="", help="Comma-separated anchors to rule out.")
    p.add_argument("--sample", action="store_true", help="Run a built-in sample.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.sample:
        brief = SAMPLE
    elif args.file:
        with open(args.file, encoding="utf-8") as fh:
            brief = fh.read()
    elif args.brief:
        brief = args.brief
    else:
        p.error("one of --brief, --file, or --sample is required")

    r = pick(brief, args.exclude.split(",") if args.exclude else None)
    print(json.dumps(r, indent=2) if args.json else _render(r))
    return 0 if r["verdict"] == "COMMIT" else 4


if __name__ == "__main__":
    sys.exit(main())
