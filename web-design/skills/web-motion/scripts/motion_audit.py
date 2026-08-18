#!/usr/bin/env python3
"""Audit motion for jank, accessibility, and vestibular safety.

Two independent failure modes, both checked here:

1. JANK — animating a property that forces layout or paint on every frame. Only
   `transform` and `opacity` can be handled by the compositor without the main thread.
   Animating `width`, `top`, `margin`, `box-shadow` or `filter` at 60fps means a layout or
   paint per frame, which is where dropped frames come from.

2. HARM — motion that triggers vestibular disorders, or that cannot be switched off.
   WCAG 2.3.3 (Animation from Interactions), 2.2.2 (Pause, Stop, Hide), 2.3.1 (Three
   Flashes).

Stdlib only. Exit codes: 0 clean/advisory, 5 = HIGH findings under --strict.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

EXTS = {".css", ".scss", ".sass", ".less", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".astro", ".html"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "out", "vendor", "__pycache__", ".venv"}

# Properties that cannot be composited: animating them costs layout or paint per frame.
LAYOUT_PROPS = ["width", "height", "top", "left", "right", "bottom", "margin", "padding",
                "font-size", "border-width", "min-width", "max-width", "min-height", "max-height"]
PAINT_PROPS = ["box-shadow", "background-position", "background-size", "border-radius",
               "color", "background-color", "filter", "backdrop-filter"]

LINE_RULES = [
    ("animating-layout-property", "HIGH",
     re.compile(r"transition(-property)?\s*:[^;}]*\b(" + "|".join(LAYOUT_PROPS) + r")\b"),
     "Animating a layout property forces reflow every frame. Use transform: translate/scale "
     "instead — it runs on the compositor."),

    ("infinite-animation", "HIGH",
     re.compile(r"animation[^;}]*\b(infinite)\b"),
     "Infinite animation. WCAG 2.2.2 requires a pause/stop/hide mechanism for anything moving "
     "longer than 5 seconds — unless it is a genuine loading indicator."),

    ("autoplay-media", "HIGH",
     re.compile(r"<(video|audio)\b[^>]*\bautoplay\b", re.I),
     "Autoplaying media. WCAG 2.2.2 (and every user) requires a control. If it is a decorative "
     "background video, it must also respect prefers-reduced-motion."),

    ("scroll-jacking", "HIGH",
     re.compile(r"(scrollerProxy|ScrollSmoother|scroll-jack|preventDefault\(\)[^\n]*wheel|"
                r"addEventListener\(\s*[\"']wheel[\"'][^)]*\{\s*passive\s*:\s*false)", re.I),
     "Scroll-jacking overrides the user's scroll. It breaks find-in-page, keyboard paging, "
     "screen readers, and trackpad momentum. Almost never worth it."),

    ("animating-paint-property", "MED",
     re.compile(r"transition(-property)?\s*:[^;}]*\b(" + "|".join(PAINT_PROPS) + r")\b"),
     "Animating a paint property repaints every frame. Acceptable for short transitions on small "
     "elements; avoid it for large surfaces or continuous animation."),

    ("transition-all", "MED",
     re.compile(r"transition\s*:\s*all\b"),
     "`transition: all` animates properties you did not intend, including layout ones added later. "
     "Name the properties."),

    ("long-duration", "MED",
     re.compile(r"(transition|animation)[^;}]*?\b([1-9]\d{3,})ms\b|(transition|animation)[^;}]*?\b([2-9](\.\d+)?|[1-9]\d+(\.\d+)?)s\b"),
     "Duration over ~1s. Beyond that the interface feels unresponsive; users perceive delay, not "
     "polish."),

    ("parallax", "MED",
     re.compile(r"\b(parallax|ScrollTrigger|scrollYProgress|useScroll|data-speed)\b", re.I),
     "Scroll-linked or parallax motion is a known vestibular trigger. It must be disabled entirely "
     "under prefers-reduced-motion, not merely shortened."),

    ("will-change-everywhere", "LOW",
     re.compile(r"will-change\s*:\s*(auto\s*)?[a-z-]+\s*(,\s*[a-z-]+\s*){2,}|will-change\s*:\s*all"),
     "Broad will-change promotes layers permanently and costs memory. Apply it just before the "
     "animation and remove it after."),
]

HAS_MOTION = re.compile(r"(transition\s*:|animation\s*:|@keyframes|animate\(|motion\.|useSpring|gsap\.)", re.I)
HAS_REDUCED = re.compile(r"prefers-reduced-motion", re.I)


def scan_text(text: str, path: str = "<input>") -> list[dict]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, sev, rx, fix in LINE_RULES:
            m = rx.search(line)
            if m:
                findings.append({"file": path, "line": lineno, "rule": name, "severity": sev,
                                 "match": m.group(0).strip()[:70], "fix": fix})
    if HAS_MOTION.search(text) and not HAS_REDUCED.search(text):
        findings.append({"file": path, "line": 0, "rule": "no-reduced-motion-support", "severity": "HIGH",
                         "match": "motion present, no prefers-reduced-motion query",
                         "fix": "WCAG 2.3.3. Add @media (prefers-reduced-motion: reduce) and collapse or "
                                "remove non-essential motion. In JS, read "
                                "matchMedia('(prefers-reduced-motion: reduce)').matches."})
    order = {"HIGH": 0, "MED": 1, "LOW": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["line"]))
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
        verdict = "UNSAFE — motion janks, or cannot be turned off"
    elif counts["MED"]:
        verdict = "COSTLY — motion works but pays for it in frames or attention"
    elif counts["LOW"]:
        verdict = "MINOR"
    else:
        verdict = "CLEAN — compositor-friendly and reduced-motion aware"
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


SAMPLE = """.panel {
  transition: width 300ms ease, box-shadow 300ms ease;
}
.spinner { animation: spin 1s linear infinite; }
.hero { transition: all 2s ease; }
<video autoplay loop src="/bg.mp4"></video>
gsap.to(".layer", { scrollTrigger: ".hero", y: 200 });
"""


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--path", help="File or directory to audit.")
    p.add_argument("--sample", action="store_true", help="Audit a built-in sample.")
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
