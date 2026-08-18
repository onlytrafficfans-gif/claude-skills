# web-design/ — Designing the best possible websites

Six skills covering the decisions that determine whether a website is distinctive, coherent,
accessible, and fast — in the order those decisions have to be made.

Ported from the best **MIT-licensed** web-design skills published on GitHub, plus the
standards they draw on (WCAG 2.2, WAI-ARIA APG, DTCG, Core Web Vitals), and deliberately
scoped to fill gaps rather than duplicate what this repository already had.

## The five lanes, in dependency order

```
aesthetic-direction  →  design-tokens  →  component-spec  →  web-motion  →  core-web-vitals
   what it looks        the named        anatomy, states,     what moves      how fast and
   like                 values           a11y contract        and its cost    stable, at p75
```

`web-design-orchestrator` routes into them, gates the brief first, and refuses to chain
silently.

| Skill | Owns | Tools |
|---|---|---|
| **web-design-orchestrator** (`context: fork`) | Brief gating, lane routing, dependency ordering | `brief_readiness.py`, `brief_classifier.py`, `design_sequence.py` |
| **aesthetic-direction** | One of eight anchors, matched exactly; anti-slop linting | `anchor_picker.py`, `anchor_tokens.py`, `slop_linter.py` |
| **design-tokens** | DTCG three tiers, WCAG contrast gate, hardcode budget | `token_validator.py`, `contrast_gate.py`, `hardcode_linter.py` |
| **component-spec** | Eight-state contract + WAI-ARIA data for 15 patterns | `state_matrix.py`, `component_audit.py` |
| **web-motion** | Motion tokens, intent planning, jank + vestibular safety | `motion_tokens.py`, `motion_plan.py`, `motion_audit.py` |
| **core-web-vitals** | LCP/INP/CLS at p75, KB budgets, markup causes | `vitals_budget.py`, `weight_budget.py`, `render_audit.py` |

17 runnable stdlib-only Python tools. Every one supports `--help`, `--sample`, and `--json`,
and exits non-zero on its gate. 18 reference documents, each citing 5-7 authoritative
sources.

## Quick start

```bash
# Is the brief specific enough to produce something non-generic?
python3 web-design/skills/web-design-orchestrator/scripts/brief_readiness.py --sample

# Commit to one aesthetic anchor
python3 web-design/skills/aesthetic-direction/scripts/anchor_picker.py --brief "..."
python3 web-design/skills/aesthetic-direction/scripts/anchor_tokens.py --list

# Find the patterns that make a page look machine-default
python3 web-design/skills/aesthetic-direction/scripts/slop_linter.py --path ./src --strict

# Gate the palette before any component is built against it
python3 web-design/skills/design-tokens/scripts/contrast_gate.py --sample

# The eight-state contract plus the ARIA keyboard map
python3 web-design/skills/component-spec/scripts/state_matrix.py --component combobox

# Convert an LCP target into kilobyte budgets a developer can act on
python3 web-design/skills/core-web-vitals/scripts/weight_budget.py --lcp-target 2.5 --profile slow-4g
```

## Slash commands

`/cs:web-design` (router) · `/cs:aesthetic` · `/cs:design-tokens` · `/cs:component-spec` ·
`/cs:web-motion` · `/cs:web-vitals` · `/cs:grill-web-design` (one forcing question per turn)

## Agents

`cs-web-design-orchestrator` — anti-generic router, gates and orders the lanes.
`cs-aesthetic-director` — commits to one anchor and holds the line on it.

## The eight aesthetic anchors

Each locks palette, typography, structure and texture to exact CSS token values. Pick one
per surface; they do not blend.

`swiss` · `industrial` · `brutalist` · `aurora` · `chaotic` · `retro-futuristic` ·
`organic` · `lo-fi`

## Attribution

| Upstream | Licence | Ported into |
|---|---|---|
| [Ilm-Alan/frontend-design](https://github.com/Ilm-Alan/frontend-design) | MIT | `aesthetic-direction` |
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | MIT | `design-tokens`, `component-spec` |
| [freshtechbro/claudedesignskills](https://github.com/freshtechbro/claudedesignskills) | MIT | `web-motion` |

**Deliberately not ported:** [mgifford/accessibility-skills](https://github.com/mgifford/accessibility-skills)
is an excellent 29-skill accessibility collection, but it is **AGPL-3.0** — incompatible
with this repository's MIT licence. Install it standalone if you need it;
`engineering-team/a11y-audit` already covers WCAG 2.2 auditing here under MIT.

## Relationship to existing skills

| Existing | This domain |
|---|---|
| `engineering-team/a11y-audit` | Remediates shipped violations. Here: contrast and state contracts set *before* code exists. Use both. |
| `product-team/ui-design-system` | Token generation and dev handoff. Here: DTCG conformance and CI enforcement. |
| `marketing/landing` | Generates a finished landing page. Here: direction, tokens, states, motion and budgets for any surface. |
| `engineering-team/senior-frontend` | React/Next implementation. Here: the spec that precedes it. |
| `product-team/apple-hig-expert` | Native Apple platforms. Here: the web. |
| `engineering/performance-profiler` | Application/server code. Here: field metrics for the rendered page. |
