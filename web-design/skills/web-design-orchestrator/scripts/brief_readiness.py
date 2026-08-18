#!/usr/bin/env python3
"""Pre-flight gate: is this design brief specific enough to build against?

A brief that names no audience, no product truth, and no anti-reference produces
a generic result no matter how good the downstream skills are. This tool scores
the brief on six dimensions and REFUSES (exit 3) below the threshold, so the
forcing questions get asked before any pixels are chosen.

Dimensions (weight):
  audience     (2) - who is this for, specifically
  product      (2) - what the thing actually does / real content it must carry
  anti_ref     (2) - what it must NOT look like (the single strongest anti-slop signal)
  reference    (1) - what good looks like, named
  constraint   (1) - brand, stack, platform, or accessibility constraints
  success      (1) - how we will know it worked

Stdlib only. Exit codes: 0 READY, 3 REFUSE (under-specified).
"""
from __future__ import annotations

import argparse
import json
import re
import sys

DIMENSIONS = [
    (
        "audience", 2,
        ["audience", "user", "customer", "for developer", "for designer", "for founder",
         "b2b", "b2c", "enterprise", "prosumer", "buyer", "visitor", "persona", "who it's for",
         "who it is for", "aimed at", "target"],
        "Who is this for, in one concrete sentence? Not 'everyone' — name the person who lands on it.",
    ),
    (
        "product", 2,
        ["product", "we sell", "we build", "the app", "the tool", "the service", "does",
         "feature", "pricing", "sign up", "checkout", "dashboard", "docs", "content",
         "copy", "real data"],
        "What does the product actually do, and what real content must the page carry? "
        "Fabricated demo data is the fastest route to a generic result.",
    ),
    (
        "anti_ref", 2,
        ["not look like", "avoid", "don't want", "do not want", "hate", "tired of", "no more",
         "anti-", "generic", "templated", "cliche", "cliché", "everyone else", "bootstrap",
         "ai-generated look", "slop"],
        "What must this NOT look like? Name a site or a pattern you are actively rejecting — "
        "this is the single highest-signal input to visual direction.",
    ),
    (
        "reference", 1,
        ["like ", "similar to", "reference", "inspiration", "moodboard", "in the style of",
         "think ", "vibe of", "linear", "stripe", "vercel", "notion", "apple"],
        "Name one or two sites that get it right, and say which specific part you want — "
        "the typography, the density, the restraint?",
    ),
    (
        "constraint", 1,
        ["brand", "logo", "palette", "colour", "color", "font", "typeface", "wcag",
         "accessib", "react", "next", "vue", "svelte", "tailwind", "wordpress", "shopify",
         "mobile", "responsive", "dark mode", "rtl", "existing design system"],
        "What is fixed? Brand assets, stack, accessibility target, existing design system.",
    ),
    (
        "success", 1,
        ["conversion", "sign-ups", "signups", "bounce", "engagement", "goal", "success",
         "metric", "kpi", "so that", "in order to", "we want people to", "measure"],
        "How will you know it worked? One measurable outcome beats a page of adjectives.",
    ),
]
MAX_SCORE = sum(w for _, w, _, _ in DIMENSIONS)
THRESHOLD = 5


def assess(brief: str) -> dict:
    text = re.sub(r"\s+", " ", brief.lower())
    found, missing, score = [], [], 0
    for name, weight, terms, question in DIMENSIONS:
        hits = [t for t in terms if t in text]
        if hits:
            score += weight
            found.append({"dimension": name, "weight": weight, "evidence": hits[:4]})
        else:
            missing.append({"dimension": name, "weight": weight, "forcing_question": question})
    missing.sort(key=lambda m: -m["weight"])
    ready = score >= THRESHOLD and len(brief.split()) >= 15
    return {
        "score": score,
        "max_score": MAX_SCORE,
        "threshold": THRESHOLD,
        "word_count": len(brief.split()),
        "verdict": "READY" if ready else "REFUSE",
        "present": found,
        "missing": missing,
        "ask_next": missing[0]["forcing_question"] if missing and not ready else None,
    }


def _render(r: dict) -> str:
    out = [
        f"verdict : {r['verdict']}  ({r['score']}/{r['max_score']}, threshold {r['threshold']})",
        f"words   : {r['word_count']}",
        "",
        "present:",
    ]
    out += [f"  + {p['dimension']} ({p['weight']}) via {', '.join(p['evidence'])}" for p in r["present"]] or ["  (none)"]
    if r["missing"]:
        out += ["", "missing:"]
        for m in r["missing"]:
            out.append(f"  - {m['dimension']} ({m['weight']})")
            out.append(f"      ask: {m['forcing_question']}")
    if r["ask_next"]:
        out += ["", "ASK THIS ONE FIRST (one question per turn):", f"  {r['ask_next']}"]
    return "\n".join(out)


SAMPLE = (
    "Landing page for our API observability tool. Audience is backend engineers evaluating us "
    "against Datadog, so it has to carry real code samples and real latency numbers, not demo "
    "data. It must NOT look like another purple-gradient SaaS template. Reference: the density "
    "of Stripe docs. Constraints: existing brand navy, React + Tailwind, WCAG AA. Success is "
    "trial sign-ups from the hero."
)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--brief", help="The design brief text.")
    p.add_argument("--file", help="Read the brief from a file.")
    p.add_argument("--sample", action="store_true", help="Run against a built-in READY sample.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    p.add_argument("--no-gate", action="store_true", help="Always exit 0 (report only).")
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

    r = assess(brief)
    print(json.dumps(r, indent=2) if args.json else _render(r))
    if r["verdict"] == "REFUSE" and not args.no_gate:
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
