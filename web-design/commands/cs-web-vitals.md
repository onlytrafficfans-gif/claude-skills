---
description: Assess Core Web Vitals (LCP, INP, CLS) at p75, convert an LCP target into per-asset-class kilobyte budgets, and audit markup for the causes — images without dimensions, lazy-loaded hero images, sync scripts, blocking fonts. Use when a site feels slow or jumpy, when Search Console reports failing vitals, or when deciding whether a library is affordable.
argument-hint: "[--lcp 3.4 --inp 145 --cls 0.28] [--audit ./src]"
---

# /cs:web-vitals — Budgets, then causes

## Step 1 — Assess (field data, p75)

```bash
python3 web-design/skills/core-web-vitals/scripts/vitals_budget.py --lcp 3.4 --inp 145 --cls 0.28 --ttfb 0.6
```

Exit 3 = at least one metric outside 'good'. Output names the priority metric, its ranked
causes, and the highest-yield first move.

Numbers come from CrUX / Search Console / RUM — **not** a local Lighthouse run. Lighthouse
cannot measure INP meaningfully.

## Step 2 — Derive a weight budget

```bash
python3 web-design/skills/core-web-vitals/scripts/weight_budget.py --lcp-target 2.5 --profile slow-4g
python3 web-design/skills/core-web-vitals/scripts/weight_budget.py --actual-js 340 --actual-images 210
```

Converts seconds into kilobytes per asset class. JS is charged at 3× transfer weight for
parse/compile/execute. `INFEASIBLE` means TTFB alone exceeds the target — that is a backend
finding.

## Step 3 — Find the causes

```bash
python3 web-design/skills/core-web-vitals/scripts/render_audit.py --path ./src --strict
```

Nine checks, each tagged with the metric it affects.

## Order of operations

When all three fail, fix **CLS** first (cheapest, most visible), then **LCP** (discovery and
priority), then **INP** (real engineering work).
