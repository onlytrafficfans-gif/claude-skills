---
name: design-tokens
description: "Build and enforce a DTCG three-tier design-token system — primitive, semantic, component — with a WCAG 2.2 contrast gate and a hardcode linter that runs in CI. Use when design values are inconsistent across a site or app, when adding dark mode or multi-brand theming, when colours and spacing are hardcoded throughout the codebase, when setting up or auditing a tokens.json / theme config / CSS custom-property layer, or when a rebrand needs to be a one-line change instead of a find-and-replace. Also use to verify a colour palette passes WCAG contrast before any component is built against it."
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "Path B (direct conversion) from plugin87/ux-ui-agent-skills (MIT)"
  distinct_from: "product-team/ui-design-system generates tokens and dev-handoff docs (design-side, one generator script). THIS skill is DTCG-spec conformance plus CI enforcement — tier-direction validation, alias-cycle detection, a WCAG contrast gate, and a hardcode budget. markdown-html/design-system is onboarding for the markdown converters only."
attribution:
  upstream: "plugin87/ux-ui-agent-skills"
  url: "https://github.com/plugin87/ux-ui-agent-skills"
  license: "MIT"
  note: "The DTCG three-tier architecture, the contrast-gate-in-CI idea, and the hardcode-lint concept derive from this project. The validators, tier-direction rule, alias-cycle detection, and references are additions."
---

# Design Tokens

> A token layer that nobody references is documentation. A token layer that CI enforces is
> infrastructure. This skill is about the difference.

## The three tiers

```
primitive   blue.600 = #2563eb                    raw values; never referenced by components
    ^
semantic    action.primary -> {primitive.blue.600}  purpose, not appearance
    ^
component   button.primary.bg -> {semantic.action.primary}   element-scoped
```

**The rule that does all the work:** aliases point *downward only*, one tier at a time.
Component may reference semantic; semantic may reference primitive. Never the reverse, and
never component straight to primitive.

When that holds, a rebrand is one primitive edit. When it does not, a rebrand is a
codemod — and the token file was never load-bearing.

## Naming: purpose, not appearance

`--color-blue-600` is a primitive. `--color-button-blue` is a bug waiting to happen: the
day the button turns green, the token name lies, and every future reader has to decide
whether to trust the name or the value.

Semantic names answer *what is this for*: `action.primary`, `text.muted`,
`surface.raised`, `border.focus`, `feedback.danger`.

## Hard rules

1. **Contrast is gated at the token layer, not audited after build.** A palette that fails
   WCAG fails on every page that uses it. `contrast_gate.py` exits 3 on failure — wire it
   into CI.
2. **Aliases point downward, one tier at a time.** `token_validator.py` exits 3 on an
   upward alias or a dangling reference, and warns on a tier skip.
3. **Dark mode swaps semantic tokens, never primitives.** `primitive.gray.900` is the same
   colour in both themes; `semantic.text.body` is what changes. Redefining primitives per
   theme is how theme systems become unmaintainable.
4. **Every token carries `$type`.** Without it, multi-platform builds cannot transform
   values correctly.
5. **A hardcode budget, enforced.** `hardcode_linter.py --max-violations N` exits 5 over
   budget. Set N to today's count and ratchet it down; a budget nobody enforces is a
   preference.
6. **The token set inherits from a committed aesthetic anchor.** If no anchor is settled,
   route to `aesthetic-direction` first — otherwise you are encoding a default.

## Workflow

### Step 1 — Inherit the anchor

```bash
python3 ../aesthetic-direction/scripts/anchor_tokens.py --anchor industrial --json
```

Those values become the **primitive** tier. Do not invent a palette here.

### Step 2 — Build the three tiers

Write `tokens.json` in DTCG format. Mark tiers explicitly:

```json
{
  "semantic": {
    "action": {
      "primary": {
        "$type": "color",
        "$value": "{primitive.blue.600}",
        "$extensions": { "tier": "semantic" }
      }
    }
  }
}
```

Tier is inferred from the top-level group name when `$extensions.tier` is absent.

### Step 3 — Validate structure

```bash
python3 scripts/token_validator.py --file tokens.json
```

Exit 3 = errors (dangling alias, upward alias, alias cycle). Fix before continuing.

### Step 4 — Gate contrast

```bash
python3 scripts/contrast_gate.py --file contrast-pairs.json
```

Check every pair that will actually render: body on surface, muted on surface, accent on
surface, focus ring on surface (`ui`, 3:1), and each again in dark mode. Failures print
the nearest passing foreground.

### Step 5 — Enforce adoption

```bash
python3 scripts/hardcode_linter.py --path ./src --max-violations 0
```

New code: budget 0. Legacy code: set the budget to today's number and ratchet.

## Forcing-question library

1. **"Is there already a token set, and is it authoritative?"**
   *Recommended:* extend it. *Why:* a second vocabulary costs more than an imperfect
   first. (Nathan Curtis, *Design Systems: Governance*.)

2. **"What does this token mean, not what colour is it?"**
   *Recommended:* name by purpose. *Why:* appearance names go stale the first time the
   appearance changes. (DTCG format spec.)

3. **"Does the palette pass AA in both themes?"**
   *Recommended:* gate at the token layer. *Why:* fixing it after components exist is a
   rebrand. (W3C, *WCAG 2.2* §1.4.3.)

4. **"When the brand colour changes, how many files change?"**
   *Recommended:* one. *Why:* if the answer is more, the tiers are not doing their job.
   (plugin87, *ux-ui-agent-skills*.)

5. **"Who enforces the hardcode budget?"**
   *Recommended:* name a CI job. *Why:* adoption is the only thing that makes tokens real.
   (Steve Souders, on budgets as constraints.)

6. **"Do you need multi-platform output?"**
   *Recommended:* if iOS/Android are in scope, `$type` correctness is mandatory now, not
   later. *Why:* retrofitting types across a large token set is tedious and error-prone.
   (DTCG format spec.)

## Scripts

| Script | Purpose | Gate |
|---|---|---|
| `scripts/token_validator.py` | DTCG structure, tier direction, alias cycles | exit 3 = errors |
| `scripts/contrast_gate.py` | WCAG 2.2 §1.4.3 / §1.4.11 ratios + fix suggestions | exit 3 = any FAIL |
| `scripts/hardcode_linter.py` | Raw values where tokens belong, with a budget | exit 5 = over budget |

All stdlib-only; all support `--help`, `--sample`, `--json`.

## References

- `references/dtcg_token_architecture.md` — the three tiers, naming, theming, cycles.
- `references/wcag_contrast_canon.md` — the ratio maths and which threshold applies where.
- `references/token_adoption_and_governance.md` — how token systems actually get adopted.

## Downstream

Hand the validated token set to **`component-spec`**, which maps component-tier tokens onto
the eight interactive states.
