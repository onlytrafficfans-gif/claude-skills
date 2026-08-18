# Web Design Canon — the sources this domain is built on

This domain is a port and synthesis of MIT-licensed work published on GitHub, plus the
standards and books those projects themselves draw on. This file records what came from
where, so the provenance is auditable.

## Ported GitHub sources (all MIT)

### Ilm-Alan/frontend-design
<https://github.com/Ilm-Alan/frontend-design> — MIT.
Contributes the **eight aesthetic anchors** (Swiss, Industrial, Brutalist, Aurora
Maximalism, Chaotic Maximalism, Retro-Futuristic, Organic, Lo-Fi), each locking palette,
typography, structure and texture to specific CSS tokens; the **content discipline** rules
(no fabricated demo data, no filler labels, no unicode-glyph icons, no AI-slop register);
and the **anchor-fidelity** principle — pick one, match it exactly, do not hybridise.
Ported into `aesthetic-direction`.

### plugin87/ux-ui-agent-skills
<https://github.com/plugin87/ux-ui-agent-skills> — MIT.
Contributes the **DTCG three-tier token architecture** (primitive → semantic → component),
the **eight-state component contract** (default, hover, focus, disabled, loading,
selected, error, read-only), the **anti-slop taste audit** heuristics, and the idea of
enforcing contrast and hardcode rules as CI gates rather than review comments. Ported into
`design-tokens` and `component-spec`.

### freshtechbro/claudedesignskills
<https://github.com/freshtechbro/claudedesignskills> — MIT.
Contributes the **web motion library landscape** — GSAP/ScrollTrigger, Framer Motion,
React Spring, Lottie, Locomotive Scroll, Barba.js — and the scroll-driven interaction
patterns. Ported into `web-motion`, with a motion budget and reduced-motion discipline
added on top.

## Deliberately NOT ported

### mgifford/accessibility-skills
<https://github.com/mgifford/accessibility-skills> — **AGPL-3.0**.
A genuinely excellent 29-skill accessibility collection. It is **not** ported: AGPL-3.0
is incompatible with this repository's MIT licence, and vendoring it would relicense
work that depends on it. It is cited here as a recommended standalone install for anyone
who needs deep accessibility coverage, and `engineering-team/a11y-audit/` already covers
WCAG 2.2 auditing under MIT.

## Standards and primary sources

- W3C, **WCAG 2.2** — <https://www.w3.org/TR/WCAG22/>
- W3C, **WAI-ARIA Authoring Practices Guide** — <https://www.w3.org/WAI/ARIA/apg/>
- Design Tokens Community Group, **DTCG format specification** —
  <https://tr.designtokens.org/format/>
- Google, **Core Web Vitals** (LCP, INP, CLS) — <https://web.dev/articles/vitals>
- Google, **Chrome UX Report (CrUX)** — field data, not lab data.
- MDN, **`prefers-reduced-motion`** —
  <https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion>

## Books and long-form

- Brad Frost, *Atomic Design* — <https://atomicdesign.bradfrost.com/>
- Ellen Lupton, *Thinking with Type* (2nd ed.)
- Josef Müller-Brockmann, *Grid Systems in Graphic Design*
- Edward Tufte, *The Visual Display of Quantitative Information*
- Val Head, *Designing Interface Animation* (Rosenfeld Media)
- Steve Souders, *High Performance Web Sites* — the budget-as-constraint argument.
- Nathan Curtis (EightShapes), design systems essays — <https://medium.com/eightshapes-llc>
- Nielsen Norman Group, usability heuristics and research method articles —
  <https://www.nngroup.com/>

## Relationship to existing skills in this repository

| Existing skill | Overlap | How this domain differs |
|---|---|---|
| `engineering-team/a11y-audit` | WCAG 2.2 | That skill *audits and remediates* shipped code. This domain sets contrast and state contracts *before* code exists. Use both. |
| `product-team/ui-design-system` | design tokens | That skill is handoff-oriented (token generation, responsive maths, dev handoff docs). `design-tokens` here is DTCG-spec and CI-gate oriented. |
| `marketing/landing` | landing pages | That skill *generates* a single-file animated landing page. This domain decides direction, tokens, states, motion and budgets for any web surface. |
| `markdown-html/design-system` | brand tokens | That is onboarding for the markdown→HTML converters specifically. |
| `product-team/apple-hig-expert` | platform UI | HIG is native Apple platforms; this domain is the web. |
