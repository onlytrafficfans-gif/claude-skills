#!/usr/bin/env python3
"""Plan one piece of motion: purpose, properties, duration, easing, reduced-motion fallback.

Motion is specified when you can say what it is FOR. This tool takes an intent and a
travel size and returns the concrete recipe — compositor-safe properties, a duration token,
an easing token, and the reduced-motion fallback, which is a required output, not an
afterthought.

Intents that carry no informational purpose are flagged rather than planned.

Stdlib only. Exit codes: 0 planned, 4 = decorative intent (justify it or cut it).
"""
from __future__ import annotations

import argparse
import json
import sys

INTENTS = {
    "feedback": {
        "purpose": "Confirm that the user's input registered.",
        "properties": ["transform: scale", "opacity", "background-color (small elements only)"],
        "duration": "--motion-fast",
        "easing": "--ease-standard",
        "reduced": "Keep it. Sub-100ms feedback is not a vestibular risk and removing it makes controls feel broken.",
        "decorative": False,
    },
    "enter": {
        "purpose": "Introduce new content and show where it came from.",
        "properties": ["opacity", "transform: translateY (8-16px)", "transform: scale (0.98 -> 1)"],
        "duration": "--motion-moderate",
        "easing": "--ease-enter",
        "reduced": "Fade only — drop the translate. Movement is the vestibular trigger, opacity is not.",
        "decorative": False,
    },
    "exit": {
        "purpose": "Remove content without leaving the user wondering where it went.",
        "properties": ["opacity", "transform: translateY", "transform: scale"],
        "duration": "--motion-quick",
        "easing": "--ease-exit",
        "reduced": "Fade only, or remove immediately. Exits should always be faster than entrances.",
        "decorative": False,
    },
    "transition": {
        "purpose": "Preserve continuity between two states or views so the user keeps their place.",
        "properties": ["transform", "opacity", "view-transition-name (where supported)"],
        "duration": "--motion-slow",
        "easing": "--ease-standard",
        "reduced": "Cross-fade with no movement, or cut directly.",
        "decorative": False,
    },
    "attention": {
        "purpose": "Direct the eye to something that changed without the user acting.",
        "properties": ["opacity", "transform: scale (subtle)", "outline-color"],
        "duration": "--motion-moderate",
        "easing": "--ease-standard",
        "reduced": "Remove the motion; keep a static highlight. Never rely on motion alone to convey a change (WCAG 1.4.1).",
        "decorative": False,
    },
    "progress": {
        "purpose": "Show that work is happening and, where possible, how much is left.",
        "properties": ["transform: translateX/rotate", "opacity"],
        "duration": "--motion-deliberate",
        "easing": "--ease-linear",
        "reduced": "Keep it — this is the WCAG 2.2.2 exception for loading indicators. Consider a static determinate bar instead.",
        "decorative": False,
    },
    "reveal": {
        "purpose": "Scroll-linked reveal of content as it enters the viewport.",
        "properties": ["opacity", "transform: translateY (small)"],
        "duration": "--motion-moderate",
        "easing": "--ease-enter",
        "reduced": "Disable entirely. Content must be visible on load — never gate content behind a scroll animation.",
        "decorative": False,
        "warning": "Reveals delay content the user asked for. Cap the travel at ~24px, never stagger more than ~4 items, "
                   "and make sure the content is present in the DOM and visible without JS.",
    },
    "parallax": {
        "purpose": "Depth impression from differential scroll speed.",
        "properties": ["transform: translate3d"],
        "duration": "scroll-linked",
        "easing": "--ease-linear",
        "reduced": "Disable entirely. Parallax is among the most reliable vestibular triggers.",
        "decorative": True,
        "warning": "Decorative. Ask what it communicates. If the answer is 'it looks premium', it is a cost with no benefit "
                   "for a measurable share of users.",
    },
    "ambient": {
        "purpose": "Continuous background motion — gradients, particles, looping video.",
        "properties": ["transform", "opacity"],
        "duration": "--motion-deliberate",
        "easing": "--ease-linear",
        "reduced": "Freeze on the first frame.",
        "decorative": True,
        "warning": "Decorative and continuous. WCAG 2.2.2 needs a pause control past 5 seconds, and it competes for "
                   "attention with the content on every frame.",
    },
}

TRAVEL_ADJUST = {
    "small": ("--motion-quick", "Small element, short distance — go faster or it feels sluggish."),
    "medium": (None, "Use the intent default."),
    "large": ("--motion-slow", "Large surface — slower, or it feels abrupt."),
    "fullscreen": ("--motion-deliberate", "Full-screen change — slowest tier, and rarely the right call."),
}


def plan(intent: str, travel: str) -> dict:
    cfg = INTENTS[intent]
    duration = cfg["duration"]
    note = TRAVEL_ADJUST[travel][1]
    override = TRAVEL_ADJUST[travel][0]
    if override and duration not in ("scroll-linked",):
        duration = override

    css = "\n".join([
        f"/* intent: {intent} — {cfg['purpose']} */",
        ".target {",
        f"  transition-property: {', '.join(p.split(':')[0].strip() for p in cfg['properties'][:2])};",
        f"  transition-duration: var({duration});" if duration != "scroll-linked" else "  /* scroll-linked: driven by scroll position, not duration */",
        f"  transition-timing-function: var({cfg['easing']});",
        "}",
        "",
        "@media (prefers-reduced-motion: reduce) {",
        f"  /* {cfg['reduced']} */",
        "  .target { transition-duration: 0.01ms; transform: none; }",
        "}",
    ])

    return {
        "intent": intent,
        "purpose": cfg["purpose"],
        "decorative": cfg["decorative"],
        "travel": travel,
        "travel_note": note,
        "properties": cfg["properties"],
        "duration_token": duration,
        "easing_token": cfg["easing"],
        "reduced_motion": cfg["reduced"],
        "warning": cfg.get("warning"),
        "css": css,
    }


def _render(r: dict) -> str:
    out = [
        f"intent    : {r['intent']}  ({'DECORATIVE' if r['decorative'] else 'functional'})",
        f"purpose   : {r['purpose']}",
        f"properties: {', '.join(r['properties'])}",
        f"duration  : var({r['duration_token']})" if r["duration_token"] != "scroll-linked" else "duration  : scroll-linked",
        f"easing    : var({r['easing_token']})",
        f"travel    : {r['travel']} — {r['travel_note']}",
        f"reduced   : {r['reduced_motion']}",
    ]
    if r["warning"]:
        out += ["", f"WARNING   : {r['warning']}"]
    out += ["", r["css"]]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--intent", help="feedback | enter | exit | transition | attention | progress | reveal | parallax | ambient")
    p.add_argument("--travel", default="medium", choices=sorted(TRAVEL_ADJUST), help="How far/large the moving thing is.")
    p.add_argument("--list", action="store_true", help="List intents and exit.")
    p.add_argument("--sample", action="store_true", help="Plan a sample 'enter' motion.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.list:
        for name, cfg in INTENTS.items():
            tag = "decorative" if cfg["decorative"] else "functional"
            print(f"{name:<12} [{tag:<10}] {cfg['purpose']}")
        return 0

    intent = "enter" if args.sample else args.intent
    if not intent:
        p.error("one of --intent, --list, or --sample is required")
    if intent not in INTENTS:
        print(f"error: unknown intent {intent!r} (try --list)", file=sys.stderr)
        return 2

    r = plan(intent, args.travel)
    print(json.dumps(r, indent=2) if args.json else _render(r))
    return 4 if r["decorative"] else 0


if __name__ == "__main__":
    sys.exit(main())
