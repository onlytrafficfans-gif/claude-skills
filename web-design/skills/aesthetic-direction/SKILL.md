---
name: aesthetic-direction
description: "Commit a website to one of eight aesthetic anchors — Swiss, Industrial, Brutalist, Aurora Maximalism, Chaotic Maximalism, Retro-Futuristic, Organic, Lo-Fi — each locking palette, typography, structure and texture to exact CSS token values, then lint the result for the patterns that make pages read as templated. Use when a site looks generic, default, templated, AI-generated, or 'like every other SaaS page'; when choosing a visual direction, art direction, or style for a web page or app; when a redesign needs a point of view; or before writing any UI code that has no agreed visual anchor. Also use to audit existing markup for placeholder content, default-palette hardcodes, purple-gradient heroes, and machine-register marketing copy."
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "Path B (direct conversion) — hybrid voice pattern over an MIT upstream"
  distinct_from: "marketing/landing generates a finished single-file landing page. THIS skill decides the visual direction any web surface commits to, and enforces it. product-team/ui-design-system handles token generation and dev handoff downstream."
attribution:
  upstream: "Ilm-Alan/frontend-design"
  url: "https://github.com/Ilm-Alan/frontend-design"
  license: "MIT"
  note: "Eight aesthetic anchors and the content-discipline rules derive from this project. Token blocks, the picker, the slop linter, and the references are additions."
---

# Aesthetic Direction

> **Reach for the unexpected. Fidelity to the anchor. Discipline on the content.
> Nothing left to default.**
>
> — the operating principle, preserved from [Ilm-Alan/frontend-design](https://github.com/Ilm-Alan/frontend-design) (MIT)

## The problem this solves

Ask any capable model to "make a clean, modern landing page" and you get the same page:
a centred hero, a purple-to-pink gradient, three feature cards with emoji icons, a
"Trusted by thousands" strip, and `rounded-2xl shadow-lg` on everything.

That is not bad taste. It is the statistical centre of everything ever written about web
design — and nothing in the request excluded it. The fix is not "try harder to be
creative." The fix is to **commit to a specific anchor before writing any markup**, and
then match that anchor exactly.

## The eight anchors

| Anchor | In one line | Best for |
|---|---|---|
| **Swiss** | Grid-disciplined, near-monochrome, one accent doing all the work | Docs, editorial, credible B2B |
| **Industrial** | Dark surface, monospace everywhere, one semantic signal colour | Engineering tooling, dashboards, observability |
| **Brutalist** | Primary colours competing equally, hard offset shadows, system fonts | Portfolios, launches, loud brands |
| **Aurora Maximalism** | Dark saturated mesh gradients under oversized variable display type | AI products, category creation |
| **Chaotic Maximalism** | Clashing pastels and neons, 3+ typefaces colliding, patterned surfaces | Music, fashion, events, zines |
| **Retro-Futuristic** | Deep black, period display faces, paired neon accents, CRT artefacts | Games, crypto, hardware |
| **Organic** | Earth tones, humanist type, soft radii, quiet grain | Wellness, food, craft, sustainability |
| **Lo-Fi** | Paper stock, mixed system fonts, slight rotation, halftone misregistration | Zines, indie products, community |

Full token blocks: `python3 scripts/anchor_tokens.py --anchor <name>`.

## Hard rules

1. **One anchor. No hybrids.** A page that is 70% Swiss and 30% Brutalist reads as
   neither — it reads as a default. If two anchors tie, ask the user; do not blend.
2. **Token fidelity is not interpretation.** The anchor's `--radius`, `--shadow`,
   `--border-width` and font stacks are the values to use. Adding a soft shadow to
   Brutalist or a radius to Swiss destroys the anchor outright.
3. **Content discipline.** Every on-screen string is either real product data or authored
   content that knows its job. Forbidden: fabricated demo data posing as real,
   filler labels, mono-caps eyebrow subtitles, unicode glyphs standing in for icons, and
   the machine marketing register ("Elevate your…", "Unlock the power of…").
4. **Name the rejected anchor out loud.** Telling the user "I chose Industrial and
   rejected Aurora" gives them a cheap moment to redirect. Silently choosing does not.
5. **One differentiator, visible.** Each anchor names a specific memorable move. If a
   stranger could not describe one distinctive thing about the page, the anchor was not
   actually committed to.
6. **Lint before shipping.** `slop_linter.py --strict` must pass with zero HIGH findings.

## Workflow

### Step 1 — Pick the anchor

```bash
python3 scripts/anchor_picker.py --file brief.md
```

Exit `0` = `COMMIT`; state the anchor and the rejected runner-up.
Exit `4` = `ASK`; two anchors tie or the brief has no style signal. Put the choice to the
user with your recommendation first. **Do not blend them.**

### Step 2 — Take the tokens

```bash
python3 scripts/anchor_tokens.py --anchor industrial
```

Paste the `:root` block. These are the values, not a starting point. Note the printed
texture rule and failure mode — they are where drift starts.

### Step 3 — Find the differentiator

The script prints one per anchor ("treat data as the ornament", "let something overlap the
viewport edge"). Do that one thing deliberately and visibly. It is what makes the page
memorable rather than merely consistent.

### Step 4 — Build, with content discipline

Write real content. If real content does not exist yet, ask for it — do not invent
plausible-looking data. Layouts designed around invented content break on arrival.

### Step 5 — Lint

```bash
python3 scripts/slop_linter.py --path ./src --strict
```

Zero HIGH findings is the gate. MED findings usually mean the token layer is missing —
route to `design-tokens`.

## Forcing-question library

One at a time. Recommendation first, then the source.

1. **"What must this NOT look like?"**
   *Recommended:* name a live site being rejected.
   *Why:* an anti-reference constrains harder than any positive one.
   (Ilm-Alan, *frontend-design*.)

2. **"Which anchor are you willing to commit to for the whole surface?"**
   *Recommended:* the picker's top result.
   *Why:* partial commitment is what produces the default look.
   (Ilm-Alan, anchor-fidelity rule.)

3. **"What is the one thing a stranger should remember about this page?"**
   *Recommended:* the anchor's named differentiator.
   *Why:* consistency without a differentiator is merely inoffensive.
   (Michael Bierut, *How to Use Graphic Design…*.)

4. **"Do you have the real content, or are we designing around a guess?"**
   *Recommended:* get the real strings before layout is fixed.
   *Why:* real content breaks fake layouts, always later than you want.
   (Karen McGrane, *Content Strategy for Mobile*.)

5. **"Does this anchor survive the accessibility target?"**
   *Recommended:* check contrast at the token stage, not after build.
   *Why:* Retro-Futuristic and Chaotic in particular need deliberate contrast work.
   (W3C, *WCAG 2.2* §1.4.3.)

6. **"If we get this wrong, what does the rebuild cost?"**
   *Recommended:* prototype one full page in the anchor before rolling it out.
   *Why:* anchors are cheap to test and expensive to swap after component work starts.
   (Nathan Curtis, *Design Systems: Governance*.)

## Scripts

| Script | Purpose | Gate |
|---|---|---|
| `scripts/anchor_picker.py` | Scores the brief across 8 anchors, commits to one | exit 4 = tie, ASK |
| `scripts/anchor_tokens.py` | Emits the exact `:root` CSS block for an anchor | exit 2 = unknown anchor |
| `scripts/slop_linter.py` | Finds 9 default-acceptance patterns in source | exit 5 = HIGH under `--strict` |
| `scripts/anchors.py` | Shared anchor data (imported, not run directly) | — |

All runnable scripts are stdlib-only and support `--help`, `--sample`, and `--json`.

## References

- `references/aesthetic_anchor_canon.md` — each anchor's lineage, tokens, and failure mode.
- `references/anti_slop_doctrine.md` — the nine patterns, why each one signals a default.
- `references/typography_and_texture.md` — type pairing and texture per anchor.

## Downstream

Once the anchor is committed, hand the token block to **`design-tokens`** to formalise it
into DTCG tiers with a contrast gate. Do not skip that step if more than one page will
use the anchor.
