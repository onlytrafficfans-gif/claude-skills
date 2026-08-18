#!/usr/bin/env python3
"""Deterministic web-design brief classifier.

Scores a free-text design brief across the five web-design lanes and returns a
route. Filename/explicit-artifact hints score 2 points; content signals score 1.

Routing rule (mirrors markdown-html-orchestrator):
  silent-route when winner >= 3 AND (runner-up == 0 OR winner >= 2 * runner-up)
  otherwise ASK one question with a recommended answer.

Stdlib only. No LLM calls.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

LANES = {
    "AESTHETIC": {
        "skill": "aesthetic-direction",
        "why": "The brief is about how it should LOOK and FEEL — visual direction, not tokens or code.",
        "strong": [
            "aesthetic", "look and feel", "vibe", "visual direction", "art direction",
            "style", "moodboard", "brutalist", "swiss", "maximalis", "retro", "lo-fi",
            "generic", "templated", "looks like ai", "boring", "bootstrap-y", "same as everyone",
        ],
        "weak": [
            "typography", "palette", "colour", "color", "font", "texture", "grain",
            "distinctive", "memorable", "brand", "personality", "redesign", "restyle",
        ],
    },
    "TOKENS": {
        "skill": "design-tokens",
        "why": "The brief is about the token layer — naming, tiers, theming, and contrast enforcement.",
        "strong": [
            "design token", "dtcg", "token file", "theming", "dark mode", "multi-brand",
            "semantic token", "primitive", "css variable", "custom propert", "tokens.json",
        ],
        "weak": [
            "consistent", "scale", "spacing scale", "type scale", "contrast", "wcag",
            "hardcoded", "hex", "palette", "theme", "tailwind config",
        ],
    },
    "COMPONENT": {
        "skill": "component-spec",
        "why": "The brief is about one reusable UI element and its states/anatomy/a11y contract.",
        "strong": [
            "component", "button", "modal", "dialog", "dropdown", "combobox", "tooltip",
            "data table", "toast", "drawer", "command palette", "form field", "checkbox",
            "radio", "switch", "tabs", "accordion", "pagination", "breadcrumb",
        ],
        "weak": [
            "variant", "state", "hover", "focus", "disabled", "loading", "anatomy",
            "aria", "keyboard", "props", "api surface", "storybook",
        ],
    },
    "MOTION": {
        "skill": "web-motion",
        "why": "The brief is about movement — transitions, scroll behaviour, and motion budget.",
        "strong": [
            "animation", "animate", "motion", "transition", "scroll effect", "scrolltrigger",
            "gsap", "framer motion", "parallax", "reveal", "page transition", "micro-interaction",
            "lottie", "spring",
        ],
        "weak": [
            "easing", "duration", "stagger", "reduced motion", "jank", "smooth",
            "hover effect", "keyframe", "fade", "slide in",
        ],
    },
    "VITALS": {
        "skill": "core-web-vitals",
        "why": "The brief is about how FAST and STABLE it feels — field metrics and budgets.",
        "strong": [
            "core web vitals", "lcp", "inp", "cls", "ttfb", "lighthouse", "pagespeed",
            "performance budget", "slow site", "loading slow", "layout shift",
        ],
        "weak": [
            "performance", "fast", "speed", "bundle size", "image optimi", "font loading",
            "render blocking", "hydration", "crux", "field data",
        ],
    },
}


def _hits(text: str, terms: list[str]) -> list[str]:
    return [t for t in terms if t in text]


def classify(brief: str) -> dict:
    text = re.sub(r"\s+", " ", brief.lower())
    scored = []
    for lane, cfg in LANES.items():
        strong = _hits(text, cfg["strong"])
        weak = _hits(text, cfg["weak"])
        score = 2 * len(strong) + len(weak)
        scored.append(
            {
                "lane": lane,
                "skill": cfg["skill"],
                "score": score,
                "why": cfg["why"],
                "strong_signals": strong,
                "weak_signals": weak,
            }
        )
    scored.sort(key=lambda r: (-r["score"], r["lane"]))
    winner, runner_up = scored[0], scored[1]

    confident = winner["score"] >= 3 and (
        runner_up["score"] == 0 or winner["score"] >= 2 * runner_up["score"]
    )
    if winner["score"] == 0:
        decision, question = "ASK", (
            "I could not detect a lane from this brief. Which are we working on: "
            "visual direction (aesthetic-direction), the token layer (design-tokens), "
            "one component (component-spec), motion (web-motion), or speed (core-web-vitals)? "
            "Recommended: aesthetic-direction — it is the upstream decision the others inherit."
        )
    elif confident:
        decision, question = "ROUTE", None
    else:
        decision, question = "ASK", (
            f"This brief reads as both {winner['lane']} and {runner_up['lane']}. "
            f"Should I start with {winner['skill']} (recommended — {winner['why']}) "
            f"or {runner_up['skill']}?"
        )

    return {
        "decision": decision,
        "route_to": winner["skill"] if decision == "ROUTE" else None,
        "recommended": winner["skill"],
        "question": question,
        "ranking": scored,
    }


def _render(result: dict) -> str:
    lines = [f"decision : {result['decision']}"]
    if result["decision"] == "ROUTE":
        lines.append(f"route_to : {result['route_to']}")
    else:
        lines.append(f"recommend: {result['recommended']}")
        lines.append(f"question : {result['question']}")
    lines.append("")
    lines.append("ranking:")
    for row in result["ranking"]:
        lines.append(f"  {row['score']:>3}  {row['lane']:<10} -> {row['skill']}")
        if row["strong_signals"]:
            lines.append(f"        strong: {', '.join(row['strong_signals'][:6])}")
    return "\n".join(lines)


SAMPLE = (
    "The marketing site works but it looks completely generic — like every other AI-generated "
    "SaaS landing page. I want a distinctive visual direction with real typography and texture, "
    "not another centered hero with a purple gradient."
)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--brief", help="Free-text design brief to classify.")
    p.add_argument("--file", help="Read the brief from a file instead of --brief.")
    p.add_argument("--sample", action="store_true", help="Run against a built-in sample brief.")
    p.add_argument("--json", action="store_true", help="Emit JSON instead of text.")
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

    result = classify(brief)
    print(json.dumps(result, indent=2) if args.json else _render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
