#!/usr/bin/env python3
"""Validate a DTCG design-token file: tiers, aliases, cycles, and naming.

Enforces the three-tier architecture that makes a token set survive a rebrand:

  primitive  raw values (blue.600 = #2563EB) — never referenced by components
  semantic   purpose aliases (action.primary -> {color.blue.600})
  component  element-scoped (button.primary.bg -> {action.primary})

The rule that does the work: a component-tier token may reference semantic, and semantic
may reference primitive, but never the reverse and never a skip from component straight
to primitive. When that holds, changing a brand colour is one primitive edit.

Stdlib only (json). Exit codes: 0 valid, 3 errors found.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

TIER_RANK = {"primitive": 0, "semantic": 1, "component": 2}
ALIAS_RX = re.compile(r"^\{([A-Za-z0-9_.\-]+)\}$")
NAME_RX = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def flatten(node: dict, path: tuple[str, ...] = ()) -> dict[str, dict]:
    """Walk a DTCG tree and return {dotted.path: token}."""
    out = {}
    for key, value in node.items():
        if key.startswith("$"):
            continue
        if isinstance(value, dict) and "$value" in value:
            out[".".join(path + (key,))] = value
        elif isinstance(value, dict):
            out.update(flatten(value, path + (key,)))
    return out


def tier_of(dotted: str, declared: dict) -> str | None:
    if dotted in declared:
        return declared[dotted]
    head = dotted.split(".", 1)[0]
    return head if head in TIER_RANK else None


def validate(doc: dict) -> dict:
    tokens = flatten(doc)
    declared = {
        name: tok["$extensions"]["tier"]
        for name, tok in tokens.items()
        if isinstance(tok.get("$extensions"), dict) and tok["$extensions"].get("tier") in TIER_RANK
    }

    errors, warnings = [], []

    for name, tok in tokens.items():
        if "$type" not in tok:
            warnings.append({"token": name, "issue": "missing-$type",
                             "detail": "DTCG $type is required for cross-platform builds."})
        for segment in name.split("."):
            if not NAME_RX.match(segment):
                warnings.append({"token": name, "issue": "naming",
                                 "detail": f"segment {segment!r} is not lowercase-kebab."})
                break

    # alias resolution + tier direction + cycles
    for name, tok in tokens.items():
        value = tok.get("$value")
        if not isinstance(value, str):
            continue
        m = ALIAS_RX.match(value.strip())
        if not m:
            continue
        target = m.group(1)
        if target not in tokens:
            errors.append({"token": name, "issue": "dangling-alias",
                           "detail": f"references {{{target}}} which does not exist."})
            continue
        src_tier, dst_tier = tier_of(name, declared), tier_of(target, declared)
        if src_tier and dst_tier:
            if TIER_RANK[dst_tier] > TIER_RANK[src_tier]:
                errors.append({"token": name, "issue": "upward-alias",
                               "detail": f"{src_tier} token references {dst_tier} token {target!r}. "
                                         "Tiers may only reference downward."})
            elif TIER_RANK[src_tier] - TIER_RANK[dst_tier] > 1:
                warnings.append({"token": name, "issue": "tier-skip",
                                 "detail": f"component token references primitive {target!r} directly; "
                                           "insert a semantic token so a rebrand stays a one-line change."})

    # cycle detection
    def chase(start: str) -> list[str] | None:
        seen, cur = [], start
        while True:
            tok = tokens.get(cur)
            if tok is None:
                return None
            val = tok.get("$value")
            if not isinstance(val, str):
                return None
            m = ALIAS_RX.match(val.strip())
            if not m:
                return None
            cur = m.group(1)
            if cur in seen or cur == start:
                return seen + [cur]
            seen.append(cur)
            if len(seen) > 32:
                return seen

    for name in tokens:
        cycle = chase(name)
        if cycle:
            errors.append({"token": name, "issue": "alias-cycle",
                           "detail": "cycle: " + " -> ".join([name] + cycle)})

    counts = {t: sum(1 for n in tokens if tier_of(n, declared) == t) for t in TIER_RANK}
    counts["untiered"] = sum(1 for n in tokens if tier_of(n, declared) is None)

    return {
        "verdict": "INVALID" if errors else ("VALID-WITH-WARNINGS" if warnings else "VALID"),
        "token_count": len(tokens),
        "tier_counts": counts,
        "errors": errors,
        "warnings": warnings,
    }


def _render(r: dict) -> str:
    out = [f"verdict: {r['verdict']}", f"tokens : {r['token_count']}",
           "tiers  : " + ", ".join(f"{k}={v}" for k, v in r["tier_counts"].items())]
    for label, key in (("errors", "errors"), ("warnings", "warnings")):
        if r[key]:
            out += ["", f"{label}:"]
            for item in r[key]:
                out.append(f"  {item['issue']}: {item['token']}")
                out.append(f"    {item['detail']}")
    return "\n".join(out)


SAMPLE = {
    "primitive": {
        "blue": {"600": {"$type": "color", "$value": "#2563eb"}},
        "gray": {"900": {"$type": "color", "$value": "#111827"}},
    },
    "semantic": {
        "action": {"primary": {"$type": "color", "$value": "{primitive.blue.600}"}},
        "text": {"body": {"$type": "color", "$value": "{primitive.gray.900}"}},
    },
    "component": {
        "button": {
            "primary-bg": {"$type": "color", "$value": "{semantic.action.primary}"},
            "primary-fg": {"$type": "color", "$value": "{primitive.gray.900}"},
            "ghost-bg": {"$type": "color", "$value": "{semantic.action.missing}"},
        }
    },
}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--file", help="Path to a DTCG token JSON file.")
    p.add_argument("--sample", action="store_true", help="Validate a built-in sample with seeded problems.")
    p.add_argument("--json", action="store_true", help="Emit JSON.")
    args = p.parse_args(argv)

    if args.sample:
        doc = SAMPLE
    elif args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                doc = json.load(fh)
        except (OSError, json.JSONDecodeError) as exc:
            print(f"error: could not read token file: {exc}", file=sys.stderr)
            return 2
    else:
        p.error("one of --file or --sample is required")

    r = validate(doc)
    print(json.dumps(r, indent=2) if args.json else _render(r))
    return 3 if r["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
