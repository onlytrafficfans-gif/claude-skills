---
name: core-web-vitals
description: "Set and enforce web performance budgets against Core Web Vitals — LCP, INP, CLS — including a page-weight budget derived from an LCP target and a connection profile, plus a static audit of the markup patterns that cause each failure. Use when a site feels slow, sluggish, or jumpy; when Lighthouse, PageSpeed Insights, or Search Console reports failing Core Web Vitals; when layout shifts on load; when deciding whether an animation library, font, or embed is affordable; or when setting a performance budget that CI can enforce. Also use to translate a seconds-based performance target into kilobyte budgets a developer can act on."
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "Path B — synthesised from Google web.dev Core Web Vitals canon, with the budget model original to this skill"
  distinct_from: "engineering/performance-profiler profiles application and server code. THIS skill is field-metric budgets for the rendered page — LCP/INP/CLS, page weight, and the markup patterns that drive them. engineering-team/senior-frontend covers bundle analysis for React/Next specifically."
---

# Core Web Vitals

> A performance budget in seconds is not actionable to the person about to add a 40KB
> animation library. A budget in kilobytes is. This skill converts one into the other, then
> checks the markup for the causes.

## The three metrics

| Metric | Measures | Good (p75) | Poor (p75) |
|---|---|---|---|
| **LCP** Largest Contentful Paint | Time until the main content is visible | ≤ 2.5s | > 4.0s |
| **INP** Interaction to Next Paint | Worst-case interaction responsiveness | ≤ 200ms | > 500ms |
| **CLS** Cumulative Layout Shift | Unexpected movement of visible content | ≤ 0.10 | > 0.25 |

**All three are evaluated at the 75th percentile of real users.** A p50 of 1.8s and a p75 of
3.4s is a failing site. Lab runs (Lighthouse) approximate; field data (CrUX, RUM) decides.

## Hard rules

1. **Field data over lab data.** Lighthouse cannot measure INP meaningfully — it needs real
   interactions. Use it to find causes, not to declare success.
2. **p75, always.** Averages hide the tail, and the tail is where the users on mid-range
   Android phones live.
3. **Never lazy-load the LCP element.** It is the single most common self-inflicted LCP
   regression. `fetchpriority="high"` and a preload instead.
4. **Every image and embed has reserved space.** `width` + `height`, or `aspect-ratio`. This
   is most of CLS.
5. **The budget is enforced or it is a preference.** Wire `weight_budget.py` into CI with
   measured values.
6. **Plan against `slow-4g`, not cable.** Planning against a desktop connection is how sites
   end up fast only for the people who built them.

## Workflow

### Step 1 — Assess what you actually have

```bash
python3 scripts/vitals_budget.py --lcp 3.4 --inp 145 --cls 0.28 --ttfb 0.6
```

Exit 3 means at least one metric is outside 'good'. Output names the priority metric, its
likely causes ranked, and the single highest-yield first move.

Get the numbers from CrUX / Search Console / your RUM, not from a local Lighthouse run.

### Step 2 — Derive a weight budget

```bash
python3 scripts/weight_budget.py --lcp-target 2.5 --profile slow-4g
```

Converts the LCP target into per-asset-class KB budgets. JavaScript is charged at 3× its
transfer weight, because bytes of JS cost parse, compile, and execute on top of download.

If it returns `INFEASIBLE`, TTFB alone exceeds the target — no front-end work fixes that,
and the answer is edge caching or a faster origin.

Compare against reality:

```bash
python3 scripts/weight_budget.py --actual-js 340 --actual-images 210 --actual-fonts 95
```

### Step 3 — Find the causes in the markup

```bash
python3 scripts/render_audit.py --path ./src --strict
```

Nine checks, each tagged with the metric it affects: images without dimensions (CLS), the
hero lazy-loaded (LCP), sync scripts in `<head>` (LCP/FCP), fonts without `display=swap`,
missing `srcset`, un-lazy iframes.

### Step 4 — Fix in priority order

**LCP** — find the actual LCP element in DevTools first. Then: preload it,
`fetchpriority="high"`, remove render-blocking resources ahead of it, serve AVIF/WebP with
`srcset`, and check TTFB is not the floor.

**CLS** — dimensions on every image and embed; reserve space for injected content (consent
bars, ads); match font fallback metrics with `size-adjust` / `ascent-override`; animate
`transform`, never layout properties.

**INP** — break up long tasks (`scheduler.yield()`), defer third-party scripts, avoid large
synchronous re-renders on input, and consider whether the page needs to hydrate at all.

### Step 5 — Verify in the field

Lab numbers move first; field numbers move over the following 28 days as the CrUX window
rolls. Do not declare victory on a Lighthouse score.

## Forcing-question library

1. **"Are these numbers from the field or from a lab run?"**
   *Recommended:* field, at p75. *Why:* lab runs cannot measure INP and systematically
   flatter you. (Google, *Core Web Vitals*.)

2. **"What is the LCP element, specifically?"**
   *Recommended:* identify it before optimising anything. *Why:* teams routinely optimise
   an image that is not the LCP element. (web.dev, *Optimize LCP*.)

3. **"What is your TTFB?"**
   *Recommended:* under 0.8s. *Why:* it is a hard floor under LCP; front-end work below it
   is wasted. (web.dev, *Optimize TTFB*.)

4. **"What device and connection are you planning for?"**
   *Recommended:* mid-range Android on slow-4g. *Why:* it is the median of the real
   audience, not of your team. (Alex Russell, *The Performance Inequality Gap*.)

5. **"Who enforces the budget, and where?"**
   *Recommended:* a CI job that fails the build. *Why:* budgets erode by 5KB at a time.
   (Steve Souders / Tim Kadlec, *Performance Budgets*.)

6. **"What is this third-party script worth?"**
   *Recommended:* measure its INP cost, then decide. *Why:* third parties are usually the
   largest single INP contributor and the least examined. (web.dev, *Third-party impact*.)

## Scripts

| Script | Purpose | Gate |
|---|---|---|
| `scripts/vitals_budget.py` | Rates LCP/INP/CLS/TTFB/FCP, names causes and first move | exit 3 = outside 'good' |
| `scripts/weight_budget.py` | LCP target + connection → per-class KB budget | exit 3 = over budget / infeasible |
| `scripts/render_audit.py` | 9 markup causes, tagged by metric | exit 5 = HIGH under `--strict` |

Stdlib-only; `--help`, `--sample`, `--json` on all three.

## References

- `references/core_web_vitals_canon.md` — what each metric measures and how it is scored.
- `references/performance_budget_method.md` — deriving KB from seconds, and enforcing it.
- `references/lcp_cls_inp_playbook.md` — the fix list per metric, in priority order.

## Upstream

The weight budget is where **`web-motion`** library choices and **`aesthetic-direction`**
font choices get priced. Bring both here before committing to them.
