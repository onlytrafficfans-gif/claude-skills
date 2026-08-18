#!/usr/bin/env python3
"""Emit a motion token scale (durations + easings) with a reduced-motion block.

Motion without tokens means every component invents its own timing, and the interface
feels assembled rather than designed. The scale below is derived from the durations that
recur across Material 3, Apple HIG, IBM Carbon and Salesforce Lightning.

Durations scale with distance and size: a small element moving a short way should be
faster than a full-screen sheet, or it feels sluggish.

Stdlib only. Exit codes: 0 ok, 2 unknown profile.
"""
from __future__ import annotations

import argparse
import json
import sys

DURATIONS = {
    "--motion-instant": ("50ms", "State flips with no travel: active/pressed, checkbox tick."),
    "--motion-fast": ("100ms", "Micro-feedback on small elements: hover, focus ring."),
    "--motion-quick": ("150ms", "Small element, short distance: tooltip, dropdown item."),
    "--motion-base": ("200ms", "The default. Most component transitions live here."),
    "--motion-moderate": ("300ms", "Medium travel: dropdown open, accordion, toast in."),
    "--motion-slow": ("400ms", "Large surfaces: modal, drawer, sheet."),
    "--motion-deliberate": ("600ms", "Full-screen or page-level transitions. Rarely correct."),
}

EASINGS = {
    "--ease-standard": ("cubic-bezier(0.2, 0, 0, 1)", "Default. Elements moving within the screen."),
    "--ease-enter": ("cubic-bezier(0, 0, 0, 1)", "Entering the screen. Decelerate into place."),
    "--ease-exit": ("cubic-bezier(0.3, 0, 1, 1)", "Leaving the screen. Accelerate out — faster than entering."),
    "--ease-emphasis": ("cubic-bezier(0.2, 0, 0, 1.2)", "Slight overshoot for a confirming moment. Use sparingly."),
    "--ease-linear": ("linear", "Continuous motion only: spinners, progress, marquees."),
}

PROFILES = {
    "restrained": {
        "note": "Swiss, Industrial, Lo-Fi. Motion confirms; it never performs.",
        "scale": 0.75,
        "allow": ["opacity", "transform: translate (small)"],
        "forbid": ["parallax", "scroll-jacking", "overshoot", "staggered reveals"],
    },
    "standard": {
        "note": "Organic, Brutalist. Motion is present and legible, not decorative.",
        "scale": 1.0,
        "allow": ["opacity", "transform: translate/scale", "short stagger"],
        "forbid": ["scroll-jacking", "autoplay video backgrounds"],
    },
    "expressive": {
        "note": "Aurora, Retro-Futuristic, Chaotic. Motion is part of the aesthetic.",
        "scale": 1.25,
        "allow": ["opacity", "transform", "scroll-linked reveals", "stagger", "overshoot"],
        "forbid": ["scroll-jacking", "motion that blocks reading", "unbounded parallax"],
    },
}


def scale_ms(value: str, factor: float) -> str:
    return f"{int(round(int(value.rstrip('ms')) * factor))}ms"


def as_css(profile: str) -> str:
    cfg = PROFILES[profile]
    lines = [
        f"/* Motion profile: {profile} — {cfg['note']} */",
        f"/* Allowed:   {', '.join(cfg['allow'])} */",
        f"/* Forbidden: {', '.join(cfg['forbid'])} */",
        ":root {",
    ]
    width = max(len(k) for k in list(DURATIONS) + list(EASINGS))
    for name, (value, why) in DURATIONS.items():
        lines.append(f"  {name.ljust(width)}: {scale_ms(value, cfg['scale'])}; /* {why} */")
    lines.append("")
    for name, (value, why) in EASINGS.items():
        lines.append(f"  {name.ljust(width)}: {value}; /* {why} */")
    lines += [
        "}",
        "",
        "/* WCAG 2.3.3 Animation from Interactions. Not optional. */",
        "@media (prefers-reduced-motion: reduce) {",
        "  *, *::before, *::after {",
        "    animation-duration: 0.01ms !important;",
        "    animation-iteration-count: 1 !important;",
        "    transition-duration: 0.01ms !important;",
        "    scroll-behavior: auto !important;",
        "  }",
        "}",
    ]
    return "\n".join(lines)


def as_dict(profile: str) -> dict:
    cfg = PROFILES[profile]
    return {
        "profile": profile,
        "note": cfg["note"],
        "allow": cfg["allow"],
        "forbid": cfg["forbid"],
        "durations": {k: {"value": scale_ms(v, cfg["scale"]), "use": why} for k, (v, why) in DURATIONS.items()},
        "easings": {k: {"value": v, "use": why} for k, (v, why) in EASINGS.items()},
        "reduced_motion": "@media (prefers-reduced-motion: reduce) — durations collapsed to 0.01ms",
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--profile", default=None, help="restrained | standard | expressive")
    p.add_argument("--list", action="store_true", help="List profiles and exit.")
    p.add_argument("--sample", action="store_true", help="Emit the standard profile.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.list:
        for name, cfg in PROFILES.items():
            print(f"{name:<12} x{cfg['scale']:<5} {cfg['note']}")
        return 0

    profile = "standard" if args.sample else args.profile
    if not profile:
        p.error("one of --profile, --list, or --sample is required")
    if profile not in PROFILES:
        print(f"error: unknown profile {profile!r} (try --list)", file=sys.stderr)
        return 2

    print(json.dumps(as_dict(profile), indent=2) if args.json else as_css(profile))
    return 0


if __name__ == "__main__":
    sys.exit(main())
