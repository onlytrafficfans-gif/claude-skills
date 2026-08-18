#!/usr/bin/env python3
"""Static audit for the markup patterns that damage LCP, CLS, and INP.

Catches the causes rather than the symptoms: images with no dimensions (CLS), the LCP image
lazy-loaded (LCP), synchronous scripts in <head> (LCP/FCP), blocking font loads (FCP/CLS),
unbounded third-party embeds (INP), and missing responsive image sources.

Static analysis cannot measure anything. It tells you where the measured problem probably
comes from, which is usually the slow part of the investigation.

Stdlib only. Exit codes: 0 clean/advisory, 5 = HIGH findings under --strict.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

EXTS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro", ".php", ".erb", ".liquid"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "out", "vendor", "__pycache__", ".venv"}

RULES = [
    ("img-no-dimensions", "HIGH", "CLS",
     re.compile(r"<img\b(?![^>]*\b(width|height|aspect-ratio|style\s*=\s*[\"'][^\"']*aspect-ratio)\b)[^>]*>", re.I),
     "Image without width/height. The browser cannot reserve space, so everything below it "
     "jumps when the image loads. Set both attributes (or aspect-ratio) even when CSS resizes it."),

    ("lazy-above-fold", "HIGH", "LCP",
     re.compile(r"<img\b(?=[^>]*\bloading\s*=\s*[\"']lazy[\"'])(?=[^>]*\b(hero|banner|above-fold|lcp)\b)[^>]*>", re.I),
     "Lazy-loading what looks like the hero image. The LCP element must never be lazy-loaded — "
     "it delays LCP by a full round trip. Use fetchpriority='high' and preload it instead."),

    ("sync-script-in-head", "HIGH", "LCP/FCP",
     re.compile(r"<script\b(?![^>]*\b(async|defer|type\s*=\s*[\"']module|type\s*=\s*[\"']application/ld\+json)\b)[^>]*\bsrc\s*=", re.I),
     "Synchronous external script. It blocks parsing and rendering until it downloads and "
     "executes. Add defer (or async if order does not matter)."),

    ("blocking-font-css", "MED", "FCP/CLS",
     re.compile(r"<link\b[^>]*fonts\.googleapis\.com[^>]*>(?![^<]*display=swap)", re.I),
     "Google Fonts stylesheet without display=swap. Text stays invisible while the font loads. "
     "Add &display=swap, and preconnect to fonts.gstatic.com."),

    ("no-font-display", "MED", "FCP",
     re.compile(r"@font-face\s*\{(?:(?!font-display)[^}])*\}", re.I),
     "@font-face without font-display. Defaults to 'block' in most browsers — up to 3s of "
     "invisible text. Use swap, or optional where a swap would shift layout."),

    ("img-no-srcset", "MED", "LCP",
     re.compile(r"<img\b(?![^>]*\b(srcset|sizes)\b)[^>]*\bsrc\s*=\s*[\"'][^\"']*\.(jpg|jpeg|png)[\"']", re.I),
     "Raster image with no srcset. Mobile downloads the desktop-sized file. Provide srcset+sizes, "
     "and prefer AVIF/WebP with a fallback."),

    ("iframe-no-lazy", "MED", "LCP/INP",
     re.compile(r"<iframe\b(?![^>]*\bloading\s*=\s*[\"']lazy[\"'])[^>]*>", re.I),
     "iframe without loading='lazy'. Embeds (video, maps, social) pull in whole third-party "
     "pages and compete for the main thread."),

    ("no-preconnect", "LOW", "LCP",
     re.compile(r"<link\b[^>]*\bhref\s*=\s*[\"']https://(fonts\.gstatic\.com|cdn\.|[a-z0-9.-]+\.cloudfront\.net)", re.I),
     "Third-party origin used without a matching preconnect. Each new origin costs DNS + TCP + "
     "TLS before the first byte."),

    ("inline-style-heavy", "LOW", "CLS",
     re.compile(r"style\s*=\s*[\"'][^\"']{160,}[\"']", re.I),
     "Very long inline style. Hard to audit for layout-shifting properties and impossible to cache."),
]

HAS_IMG = re.compile(r"<img\b", re.I)
HAS_PRELOAD = re.compile(r"<link\b[^>]*rel\s*=\s*[\"']preload[\"']", re.I)
HAS_FETCHPRIORITY = re.compile(r"fetchpriority\s*=\s*[\"']high[\"']", re.I)


def scan_text(text: str, path: str = "<input>") -> list[dict]:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for name, sev, metric, rx, fix in RULES:
            m = rx.search(line)
            if m:
                findings.append({"file": path, "line": lineno, "rule": name, "severity": sev,
                                 "metric": metric, "match": m.group(0)[:70].replace("\n", " "),
                                 "fix": fix})
    if HAS_IMG.search(text) and not HAS_PRELOAD.search(text) and not HAS_FETCHPRIORITY.search(text):
        findings.append({"file": path, "line": 0, "rule": "no-lcp-priority-hint", "severity": "MED",
                         "metric": "LCP",
                         "match": "images present, no preload and no fetchpriority='high'",
                         "fix": "The browser discovers the LCP image late. Preload it, or set "
                                "fetchpriority='high' on it, so it starts downloading immediately."})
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
    by_metric: dict[str, int] = {}
    for f in findings:
        counts[f["severity"]] += 1
        by_metric[f["metric"]] = by_metric.get(f["metric"], 0) + 1
    if counts["HIGH"]:
        verdict = "LIKELY FAILING — HIGH findings map directly onto LCP or CLS"
    elif counts["MED"]:
        verdict = "HEADROOM — fixable causes present"
    elif counts["LOW"]:
        verdict = "MINOR"
    else:
        verdict = "CLEAN — no static causes found (confirm with field data)"
    return {"verdict": verdict, "counts": counts, "by_metric": by_metric,
            "total": len(findings), "findings": findings}


def _render(r: dict) -> str:
    c = r["counts"]
    out = [f"verdict : {r['verdict']}",
           f"findings: {r['total']}  (HIGH {c['HIGH']} / MED {c['MED']} / LOW {c['LOW']})"]
    if r["by_metric"]:
        out.append("affects : " + ", ".join(f"{k}={v}" for k, v in sorted(r["by_metric"].items())))
    if r["findings"]:
        out.append("")
        seen = set()
        for f in r["findings"]:
            loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
            out.append(f"  [{f['severity']:<4}] [{f['metric']:<8}] {loc}  {f['rule']}")
            out.append(f"           {f['match']}")
            if f["rule"] not in seen:
                out.append(f"           fix: {f['fix']}")
                seen.add(f["rule"])
    return "\n".join(out)


SAMPLE = """<head>
  <script src="/analytics.js"></script>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter">
</head>
<body>
  <img class="hero" src="/hero.jpg" loading="lazy">
  <img src="/photo.png">
  <iframe src="https://www.youtube.com/embed/x"></iframe>
</body>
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
