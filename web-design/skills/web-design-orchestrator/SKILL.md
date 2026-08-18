---
name: web-design-orchestrator
description: "Router for the web-design domain. Classifies a website design brief into one of five lanes — visual direction (aesthetic-direction), the token layer (design-tokens), a single UI element (component-spec), movement (web-motion), or speed and stability (core-web-vitals) — orders them by dependency, and gates on brief specificity before any work starts. Use when someone asks to design, redesign, restyle, or improve the look, feel, consistency, motion, or speed of a website or web app, or says a site looks generic, templated, inconsistent, sluggish, or AI-generated. Also use when the request spans more than one of those lanes and the order of work matters."
license: MIT
context: fork
metadata:
  version: 1.0.0
  build_pattern: "Path B (direct conversion) — domain orchestrator, research-ops shape"
  distinct_from: "markdown-html-orchestrator routes existing markdown documents to HTML converters. THIS skill routes website design work. marketing/landing generates a landing page from scratch; this domain decides how any web surface should look, move, and perform."
---

# Web Design Orchestrator

> Five lanes, one order. This skill decides which lane a brief belongs to, refuses to
> start on an under-specified brief, and never silently chains one lane into the next.

## Why this exists

Most "make the site look better" requests fail for one of two reasons, and neither is
a lack of taste:

1. **The brief is too thin to be non-generic.** A brief with no audience, no product
   truth, and no anti-reference has already decided the outcome: something templated.
   Specificity is upstream of taste.
2. **The work is done in the wrong order.** Components get built against a palette that
   has not been decided; motion gets designed before anyone has written down a
   performance budget. Then it all gets rebuilt.

This orchestrator addresses both mechanically, before any visual decision is made.

## The five lanes

| Lane | Skill | Owns the question |
|---|---|---|
| AESTHETIC | `aesthetic-direction` | What does it look and feel like? |
| TOKENS | `design-tokens` | What are the named values that encode that look? |
| COMPONENT | `component-spec` | What are this element's anatomy, states, and a11y contract? |
| MOTION | `web-motion` | How does it move, and what does that movement cost? |
| VITALS | `core-web-vitals` | How fast and stable does it feel in the field? |

They are **not peers**. Each inherits from the one above:

```
aesthetic-direction -> design-tokens -> component-spec -> web-motion -> core-web-vitals
```

## Hard rules

1. **Refuse an under-specified brief.** Run `brief_readiness.py`. Below the threshold,
   ask the single highest-weight forcing question and stop. Do not guess an audience.
2. **Never silently chain.** Routing to a lane is announced with the reason. Moving to a
   second lane is a new decision the user makes, not a continuation you assume.
3. **Never work downstream of an undecided upstream lane without writing the assumption
   down.** `design_sequence.py` surfaces this. An assumption in writing is fine; an
   invisible one is rework.
4. **One question per turn.** When the brief is thin, ask the top-ranked question and
   wait. Do not present a six-question intake form.
5. **The route is a recommendation with a reason, never a silent hand-off.** If
   confidence is below threshold, ask — with your recommendation stated first.

## Workflow

### Step 1 — Gate the brief

```bash
python3 scripts/brief_readiness.py --file brief.md
```

Exit `3` means REFUSE. Ask the printed `ASK THIS ONE FIRST` question and stop. Exit `0`
means proceed.

### Step 2 — Classify

```bash
python3 scripts/brief_classifier.py --file brief.md
```

`decision: ROUTE` — state the lane and why, then invoke that skill.
`decision: ASK` — put the printed question to the user, recommendation first.

### Step 3 — Order the work

```bash
python3 scripts/design_sequence.py --want tokens,component --decided aesthetic
```

`REORDER-OR-ASSUME` means at least one lane sits downstream of something undecided.
Either settle it first, or record the assumption in the brief before continuing.

### Step 4 — Hand off

Name the skill, the reason, and what it will inherit. Then stop and let it run.

## Forcing-question library

Walk these one at a time. Each carries a recommended answer and a source.

1. **"What must this NOT look like?"**
   *Recommended:* name a specific site or pattern being rejected.
   *Why:* an anti-reference constrains the space far harder than a positive one.
   (Ilm-Alan, *frontend-design* — commit to an anchor, reject hybrid drift.)

2. **"Who lands on this page, and what do they already believe?"**
   *Recommended:* one concrete person, not a segment.
   *Why:* register, density, and proof type all follow from the reader.
   (Nielsen Norman Group, *Personas Make Users Memorable*.)

3. **"What real content must this carry?"**
   *Recommended:* paste the actual strings, numbers, and code samples.
   *Why:* layouts designed around lorem ipsum break on real content, and fabricated demo
   data is the strongest tell of a generic result. (Ilm-Alan, content-discipline rules.)

4. **"Is there an existing design system, and is it authoritative?"**
   *Recommended:* if one exists, extend it; do not fork it.
   *Why:* a second token vocabulary costs more than an imperfect first one.
   (Nathan Curtis, *Design Systems: Governance*.)

5. **"What is the accessibility target, and is it contractual?"**
   *Recommended:* WCAG 2.2 AA as the floor.
   *Why:* contrast and focus decisions are cheap up front and expensive to retrofit.
   (W3C, *WCAG 2.2*.)

6. **"What is the performance budget, and who enforces it?"**
   *Recommended:* name a person and a CI gate, not a number alone.
   *Why:* an unenforced budget is a preference. (Google, *Core Web Vitals*.)

## Scripts

| Script | Purpose | Gate |
|---|---|---|
| `scripts/brief_readiness.py` | Scores brief specificity on 6 dimensions | exit 3 = REFUSE |
| `scripts/brief_classifier.py` | Scores 5 lanes, routes or asks | ROUTE / ASK |
| `scripts/design_sequence.py` | Dependency-orders lanes, flags rework risk | CLEAN / REORDER-OR-ASSUME |

All three are stdlib-only, take `--help` and `--sample`, and emit `--json`.

## References

- `references/design_brief_canon.md` — what a brief must carry, and why thin briefs go generic.
- `references/lane_routing_patterns.md` — the scoring model and the never-silently-chain rule.
- `references/web_design_canon.md` — the sources this domain is built on.

## Attribution

The anti-generic framing and the anchor-commitment discipline derive from
[Ilm-Alan/frontend-design](https://github.com/Ilm-Alan/frontend-design) (MIT).
The lane decomposition draws on [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) (MIT).
