#!/usr/bin/env python3
"""Generate the eight-state contract for a component.

Most component bugs are missing states, not wrong colours. A component is specified when
every variant has a defined appearance and behaviour in all eight states:

  default  hover  focus  active  disabled  loading  selected  error

Each state gets a token slot and a non-colour signal, because WCAG 1.4.1 forbids colour
being the only carrier of meaning.

Stdlib only. Exit codes: 0 ok, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import sys

from aria_patterns import PATTERNS, resolve

STATES = [
    ("default", "The resting state. Everything else is defined relative to it.",
     "—", True),
    ("hover", "Pointer over the element. Must never be the ONLY affordance — touch has no hover.",
     "background or border shift", False),
    ("focus", "Keyboard focus. Use :focus-visible so pointer clicks do not paint a ring.",
     "focus ring, >= 3:1 against adjacent colours (WCAG 1.4.11)", True),
    ("active", "Being pressed. Short-lived but its absence makes a control feel dead.",
     "depress / scale / darken", False),
    ("disabled", "Not currently operable. Prefer aria-disabled + intercepted handler over [disabled] when the control must stay discoverable.",
     "reduced opacity AND cursor change AND removed hover", True),
    ("loading", "Work in progress. Must announce to assistive tech, not just spin.",
     "spinner or skeleton + aria-busy='true'", True),
    ("selected", "Chosen among peers. Distinct from focus and from active.",
     "persistent marker (check, underline, filled bg) + aria-selected/aria-current", False),
    ("error", "Invalid or failed. Colour alone is never sufficient.",
     "icon + message text + aria-invalid='true' + aria-describedby", False),
]

TOKEN_SLOTS = ["bg", "fg", "border", "shadow", "outline"]


def build(component: str, variants: list[str], required_only: bool) -> dict:
    key = resolve(component)
    pattern = PATTERNS.get(key) if key else None

    rows = []
    for name, purpose, signal, required in STATES:
        if required_only and not required:
            continue
        rows.append(
            {
                "state": name,
                "required": required,
                "purpose": purpose,
                "non_color_signal": signal,
                "token_slots": {
                    slot: f"{component}.{{variant}}.{name}.{slot}" for slot in TOKEN_SLOTS
                },
            }
        )

    spec = {
        "component": component,
        "resolved_pattern": key,
        "variants": variants,
        "state_count": len(rows),
        "cells": len(rows) * len(variants),
        "states": rows,
    }
    if pattern:
        spec["accessibility"] = {
            "apg": pattern["apg"],
            "native_element": pattern["native"],
            "roles": pattern["roles"],
            "attributes": pattern["attributes"],
            "keyboard": pattern["keyboard"],
            "focus_behaviour": pattern["focus"],
            "common_pitfall": pattern["pitfall"],
        }
    else:
        spec["accessibility"] = {
            "note": f"No WAI-ARIA pattern matched {component!r}. "
                    "Check the APG index before inventing roles: https://www.w3.org/WAI/ARIA/apg/patterns/"
        }
    return spec


def _render(spec: dict) -> str:
    out = [
        f"component : {spec['component']}"
        + (f"  (ARIA pattern: {spec['resolved_pattern']})" if spec["resolved_pattern"] else "  (no ARIA pattern matched)"),
        f"variants  : {', '.join(spec['variants'])}",
        f"matrix    : {spec['state_count']} states x {len(spec['variants'])} variants = {spec['cells']} cells to define",
        "",
        "states:",
    ]
    for s in spec["states"]:
        flag = "REQUIRED" if s["required"] else "optional"
        out.append(f"  {s['state']:<9} [{flag}]")
        out.append(f"     purpose: {s['purpose']}")
        out.append(f"     signal : {s['non_color_signal']}")
    a = spec["accessibility"]
    out.append("")
    out.append("accessibility:")
    if "note" in a:
        out.append(f"  {a['note']}")
    else:
        out.append(f"  native   : {a['native_element']}")
        out.append(f"  roles    : {', '.join(a['roles'])}")
        out.append(f"  attrs    : {', '.join(a['attributes'])}")
        out.append("  keyboard :")
        for combo, effect in a["keyboard"].items():
            out.append(f"     {combo:<22} {effect}")
        out.append(f"  focus    : {a['focus_behaviour']}")
        out.append(f"  pitfall  : {a['common_pitfall']}")
        out.append(f"  apg      : {a['apg']}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--component", help="Component name, e.g. button, combobox, modal, tabs.")
    p.add_argument("--variants", default="primary,secondary", help="Comma-separated variants.")
    p.add_argument("--required-only", action="store_true", help="Only the four always-required states.")
    p.add_argument("--list-patterns", action="store_true", help="List known ARIA patterns and exit.")
    p.add_argument("--sample", action="store_true", help="Build a sample spec for a button.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.list_patterns:
        for key, val in PATTERNS.items():
            print(f"{key:<12} native={val['native']:<28} {val['apg']}")
        return 0

    if args.sample:
        component, variants = "button", ["primary", "secondary", "ghost"]
    else:
        if not args.component:
            p.error("one of --component, --list-patterns, or --sample is required")
        component = args.component
        variants = [v.strip() for v in args.variants.split(",") if v.strip()]
        if not variants:
            print("error: --variants must list at least one variant", file=sys.stderr)
            return 2

    spec = build(component, variants, args.required_only)
    print(json.dumps(spec, indent=2) if args.json else _render(spec))
    return 0


if __name__ == "__main__":
    sys.exit(main())
