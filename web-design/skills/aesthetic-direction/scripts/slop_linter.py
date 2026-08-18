#!/usr/bin/env python3
"""Detect the tells of generic, machine-default web design.

Scans HTML / CSS / JSX / TSX / Vue / Svelte source for the patterns that make a page read
as templated: fabricated demo data, default-palette hardcodes, the purple-gradient hero,
AI-register marketing copy, emoji standing in for icons, and mono-caps eyebrow subtitles.

None of these are bugs. Each is a place where a default was accepted instead of a
decision being made. That is precisely what makes a site look like every other site.

Stdlib only. Exit codes: 0 clean (or non-strict), 5 = HIGH findings under --strict.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

EXTS = {".html", ".htm", ".css", ".scss", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "out", "vendor", "__pycache__", ".venv"}

RULES = [
    ("placeholder-content", "HIGH",
     r"\b(lorem ipsum|dolor sit amet|john doe|jane doe|jane@example\.com|foo@bar\.com|acme (inc|corp)|your company name|placeholder text)\b",
     "Fabricated demo data. Replace with the product's real strings, numbers, and names — "
     "this is the single strongest tell of generated design work."),

    ("default-gradient-hero", "HIGH",
     r"(linear-gradient\([^)]*(#6366f1|#8b5cf6|#a855f7|#7c3aed|rebeccapurple)|from-(purple|indigo|violet)-\d{3}\s+to-(pink|blue|fuchsia)-\d{3})",
     "The default purple/indigo gradient. If Aurora is genuinely the anchor, make the "
     "typography the subject and demote the gradient to a background."),

    ("ai-register-copy", "HIGH",
     r"\b(elevate your|unlock the (power|potential)|take your \w+ to the next level|seamlessly integrat|"
     r"in today's fast-paced|revolutioniz|game-chang|supercharge your|effortlessly \w+|"
     r"empower(ing)? (your|teams)|the future of \w+ is here)\b",
     "Marketing copy in the machine register. Rewrite from the product truth: say what it "
     "does and for whom, in the words a user would use."),

    ("emoji-as-icon", "MED",
     r"(<(h[1-6]|li|button|span)[^>]*>\s*[\U0001F300-\U0001FAFF✨✅⚡✔⭐]|"
     r">\s*[\U0001F680✨✅⚡]\s*<)",
     "Emoji used as an icon. Emoji render differently per platform, carry no semantics for "
     "screen readers, and mark the page as unconsidered. Use a real icon set or none."),

    ("default-palette-hardcode", "MED",
     r"\b(bg|text|border|ring)-(gray|slate|zinc|blue|indigo|purple)-(50|100|200|300|400|500|600|700|800|900)\b",
     "Default framework palette used directly. This is where a token layer should be — "
     "route to design-tokens so the palette is a decision, not a default."),

    ("mono-caps-eyebrow", "MED",
     r"(uppercase[^\"'>]*tracking-(wide|wider|widest)|tracking-(wide|wider|widest)[^\"'>]*uppercase|"
     r"text-transform:\s*uppercase;[^}]*letter-spacing:\s*0\.[12])",
     "The mono-caps eyebrow subtitle above every heading. It is filler structure — cut it "
     "or replace it with real content."),

    ("generic-cta", "LOW",
     r">\s*(get started|learn more|read more|click here|sign up now|discover more)\s*<",
     "Generic call to action. Name the actual next step ('Start a 14-day trial', "
     "'Read the API reference')."),

    ("default-card-chrome", "LOW",
     r"(rounded-(xl|2xl)[^\"'>]*shadow-(md|lg|xl)|shadow-(md|lg|xl)[^\"'>]*rounded-(xl|2xl))",
     "The default rounded-card-with-shadow. Six of the eight anchors forbid this "
     "combination outright — check it against your chosen anchor's tokens."),

    ("fake-social-proof", "LOW",
     r"\b(trusted by (thousands|millions|leading)|as seen (in|on)|loved by \d+[km]?\+? (users|teams|developers))\b",
     "Unsubstantiated social proof. Either name the customers or remove the section."),
]

COMPILED = [(name, sev, re.compile(pat, re.I), fix) for name, sev, pat, fix in RULES]
SEV_ORDER = {"HIGH": 0, "MED": 1, "LOW": 2}


def scan_text(text: str, path: str = "<input>") -> list[dict]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, sev, rx, fix in COMPILED:
            m = rx.search(line)
            if m:
                findings.append(
                    {
                        "file": path,
                        "line": lineno,
                        "rule": name,
                        "severity": sev,
                        "match": m.group(0)[:70],
                        "fix": fix,
                    }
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
            targets += [
                os.path.join(dirpath, f)
                for f in filenames
                if os.path.splitext(f)[1].lower() in EXTS
            ]
    for path in targets:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                findings += scan_text(fh.read(), path)
        except OSError:
            continue
    findings.sort(key=lambda f: (SEV_ORDER[f["severity"]], f["file"], f["line"]))
    return findings


def summarize(findings: list[dict]) -> dict:
    counts = {"HIGH": 0, "MED": 0, "LOW": 0}
    for f in findings:
        counts[f["severity"]] += 1
    if counts["HIGH"]:
        verdict = "GENERIC — fix the HIGH findings before shipping"
    elif counts["MED"]:
        verdict = "DRIFTING — defaults accepted where decisions belong"
    elif counts["LOW"]:
        verdict = "MOSTLY COMMITTED — minor cleanup"
    else:
        verdict = "CLEAN — no default-acceptance patterns detected"
    return {"verdict": verdict, "counts": counts, "total": len(findings), "findings": findings}


def _render(r: dict) -> str:
    c = r["counts"]
    out = [f"verdict: {r['verdict']}", f"findings: {r['total']}  (HIGH {c['HIGH']} / MED {c['MED']} / LOW {c['LOW']})"]
    if r["findings"]:
        out.append("")
        seen_rules = set()
        for f in r["findings"]:
            out.append(f"  [{f['severity']:<4}] {f['file']}:{f['line']}  {f['rule']}")
            out.append(f"           matched: {f['match']}")
            if f["rule"] not in seen_rules:
                out.append(f"           fix: {f['fix']}")
                seen_rules.add(f["rule"])
    return "\n".join(out)


SAMPLE = """<section class="bg-gradient-to-r from-purple-600 to-pink-500 text-center">
  <p class="uppercase tracking-widest text-xs">Introducing</p>
  <h1>✨ Elevate your workflow</h1>
  <p class="text-gray-600">Lorem ipsum dolor sit amet, consectetur.</p>
  <a class="rounded-2xl shadow-lg" href="/x">Get Started</a>
  <span>Trusted by thousands of teams</span>
</section>
"""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--path", help="File or directory to scan.")
    p.add_argument("--sample", action="store_true", help="Scan a built-in slop sample.")
    p.add_argument("--strict", action="store_true", help="Exit 5 when HIGH findings exist.")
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

    r = summarize(findings)
    print(json.dumps(r, indent=2) if args.json else _render(r))
    if args.strict and r["counts"]["HIGH"]:
        return 5
    return 0


if __name__ == "__main__":
    sys.exit(main())
