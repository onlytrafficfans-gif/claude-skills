#!/usr/bin/env python3
"""Audit a component's source for missing states and broken interaction contracts.

Checks the failures that survive visual review because they are invisible on a mouse and
a full-sighted pass: focus rings removed without replacement, hover with no keyboard
equivalent, click handlers on non-interactive elements, positive tabindex, icon-only
controls with no accessible name, and images without alt.

This is a static heuristic pass, not a substitute for axe-core or a keyboard walkthrough.
It catches the cheap things early so the expensive review finds the real problems.

Stdlib only. Exit codes: 0 clean or advisory, 5 = HIGH findings under --strict.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

EXTS = {".html", ".htm", ".css", ".scss", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "out", "vendor", "__pycache__", ".venv"}

LINE_RULES = [
    ("clickable-non-interactive", "HIGH",
     re.compile(r"<(div|span|li|td|p)\b[^>]*\son(Click|click)\s*=", re.I),
     "Click handler on a non-interactive element: no keyboard activation, no role, no disabled "
     "semantics. Use <button type='button'> — or add role, tabindex='0', and Enter/Space handlers."),

    ("positive-tabindex", "HIGH",
     re.compile(r"tabindex\s*=\s*[\"']?\s*[1-9]", re.I),
     "Positive tabindex overrides document order and breaks the tab sequence for the whole page. "
     "Use 0 (focusable, natural order) or -1 (programmatically focusable only)."),

    ("img-no-alt", "HIGH",
     re.compile(r"<img\b(?![^>]*\balt\s*=)[^>]*>", re.I),
     "<img> without alt. Decorative images need alt=\"\"; meaningful ones need a description "
     "(WCAG 1.1.1)."),

    ("focus-removed", "HIGH",
     re.compile(r"outline\s*:\s*(none|0)\b", re.I),
     "Focus outline removed. If you remove it you must replace it with a visible indicator at "
     ">= 3:1 contrast (WCAG 1.4.11, 2.4.7). Prefer restyling :focus-visible over removing outline."),

    ("mouse-only-handler", "MED",
     re.compile(r"\bon(MouseOver|MouseEnter|mouseover|mouseenter)\s*=", re.I),
     "Pointer-only handler. Pair it with onFocus/onBlur so keyboard users get the same behaviour "
     "(WCAG 2.1.1)."),

    ("icon-button-no-name", "MED",
     re.compile(r"<button\b(?![^>]*(aria-label|aria-labelledby|title))[^>]*>\s*<(svg|i|span[^>]*class=\"[^\"]*icon)", re.I),
     "Icon-only button with no accessible name. Add aria-label, or visually-hidden text inside."),

    ("input-no-label", "MED",
     re.compile(r"<input\b(?![^>]*(aria-label|aria-labelledby|id\s*=))[^>]*type\s*=\s*[\"'](text|email|password|search|tel|url|number)", re.I),
     "Input with no id to pair with a <label> and no aria-label. Placeholder is not a label "
     "(WCAG 3.3.2)."),

    ("aria-hidden-focusable", "MED",
     re.compile(r"aria-hidden\s*=\s*[\"']true[\"'][^>]*\b(tabindex\s*=\s*[\"']?0|href=)", re.I),
     "aria-hidden on a focusable element. Keyboard users can reach something screen readers "
     "cannot see — the worst of both."),

    ("role-menu-for-nav", "LOW",
     re.compile(r"role\s*=\s*[\"']menu[\"'][^>]*>|<nav\b[^>]*role\s*=\s*[\"']menu", re.I),
     "role='menu' means an application menu, not site navigation. Plain navigation should be "
     "<nav> containing a list of links."),
]

# File-level checks: presence/absence across the whole file.
HAS_HOVER = re.compile(r":hover\b")
HAS_FOCUS_VISIBLE = re.compile(r":focus-visible\b")
HAS_FOCUS = re.compile(r":focus\b")
HAS_DISABLED = re.compile(r"\b(disabled|aria-disabled)\b", re.I)
HAS_LOADING = re.compile(r"\b(loading|isLoading|pending|aria-busy)\b", re.I)
HAS_ARIA_BUSY = re.compile(r"aria-busy", re.I)
HAS_TRANSITION = re.compile(r"\b(transition|animation)\s*:", re.I)
HAS_REDUCED_MOTION = re.compile(r"prefers-reduced-motion", re.I)


def scan_text(text: str, path: str = "<input>") -> list[dict]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, sev, rx, fix in LINE_RULES:
            m = rx.search(line)
            if m:
                findings.append({"file": path, "line": lineno, "rule": name, "severity": sev,
                                 "match": m.group(0)[:70].replace("\n", " "), "fix": fix})

    if HAS_HOVER.search(text) and not HAS_FOCUS_VISIBLE.search(text) and not HAS_FOCUS.search(text):
        findings.append({"file": path, "line": 0, "rule": "hover-without-focus", "severity": "HIGH",
                         "match": ":hover present, no :focus/:focus-visible",
                         "fix": "Every hover affordance needs a keyboard equivalent. Touch devices have no "
                                "hover either — a hover-only affordance is invisible there too (WCAG 2.1.1)."})

    if HAS_FOCUS.search(text) and not HAS_FOCUS_VISIBLE.search(text):
        findings.append({"file": path, "line": 0, "rule": "focus-not-focus-visible", "severity": "LOW",
                         "match": ":focus without :focus-visible",
                         "fix": "Prefer :focus-visible so a mouse click does not paint a ring while keyboard "
                                "focus still does."})

    if HAS_LOADING.search(text) and not HAS_ARIA_BUSY.search(text):
        findings.append({"file": path, "line": 0, "rule": "loading-not-announced", "severity": "MED",
                         "match": "loading state present, no aria-busy",
                         "fix": "A spinner is invisible to a screen reader. Set aria-busy='true' on the "
                                "region, or announce via a live region."})

    if HAS_TRANSITION.search(text) and not HAS_REDUCED_MOTION.search(text):
        findings.append({"file": path, "line": 0, "rule": "motion-no-reduced-query", "severity": "MED",
                         "match": "transition/animation present, no prefers-reduced-motion",
                         "fix": "Wrap or override motion under @media (prefers-reduced-motion: reduce) "
                                "(WCAG 2.3.3). See the web-motion skill."})

    if not HAS_DISABLED.search(text):
        findings.append({"file": path, "line": 0, "rule": "no-disabled-state", "severity": "LOW",
                         "match": "no disabled/aria-disabled found",
                         "fix": "If this component can ever be inoperable, the disabled state needs a "
                                "defined appearance and semantics. If it cannot, ignore this."})
    return findings


def scan_path(root: str) -> list[dict]:
    findings = []
    if os.path.isfile(root):
        targets = [root]
    else:
        targets = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            targets += [os.path.join(dirpath, f) for f in filenames
                        if os.path.splitext(f)[1].lower() in EXTS]
    for path in targets:
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                findings += scan_text(fh.read(), path)
        except OSError:
            continue
    order = {"HIGH": 0, "MED": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"]))
    return findings


def summarize(findings: list[dict]) -> dict:
    counts = {"HIGH": 0, "MED": 0, "LOW": 0}
    for f in findings:
        counts[f["severity"]] += 1
    if counts["HIGH"]:
        verdict = "BROKEN CONTRACT — HIGH findings block keyboard or screen-reader users"
    elif counts["MED"]:
        verdict = "INCOMPLETE — states defined visually but not semantically"
    elif counts["LOW"]:
        verdict = "MINOR — worth a look"
    else:
        verdict = "CLEAN — no static contract violations found (still walk it with a keyboard)"
    return {"verdict": verdict, "counts": counts, "total": len(findings), "findings": findings}


def _render(r: dict) -> str:
    c = r["counts"]
    out = [f"verdict : {r['verdict']}",
           f"findings: {r['total']}  (HIGH {c['HIGH']} / MED {c['MED']} / LOW {c['LOW']})"]
    if r["findings"]:
        out.append("")
        seen = set()
        for f in r["findings"]:
            loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
            out.append(f"  [{f['severity']:<4}] {loc}  {f['rule']}")
            out.append(f"           {f['match']}")
            if f["rule"] not in seen:
                out.append(f"           fix: {f['fix']}")
                seen.add(f["rule"])
    return "\n".join(out)


SAMPLE = """<div class="card" onClick={open} tabindex="3">
  <img src="/logo.png">
  <button><svg aria-hidden="true" /></button>
  <input type="email" placeholder="Email" />
</div>
<style>
.card:hover { background: #eee; transition: background 200ms; }
.card { outline: none; }
</style>
"""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--path", help="Component file or directory to audit.")
    p.add_argument("--sample", action="store_true", help="Audit a built-in broken sample.")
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
