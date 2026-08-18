---
name: component-spec
description: "Specify a reusable UI component completely before building it — anatomy, variants, the eight interactive states (default, hover, focus, active, disabled, loading, selected, error), token mapping, and the WAI-ARIA keyboard and role contract. Use when designing or reviewing a button, input, modal, dropdown, combobox, tabs, table, toast, drawer, tooltip, or any other reusable UI element; when a component looks right but breaks on keyboard or screen reader; when states are missing or inconsistent across a component library; or before writing component code that has no agreed state contract. Also use to audit existing component source for removed focus rings, hover-only affordances, click handlers on divs, and missing accessible names."
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "Path B (direct conversion) from plugin87/ux-ui-agent-skills (MIT)"
  distinct_from: "engineering-team/a11y-audit remediates WCAG violations across a shipped codebase. THIS skill specifies one component's state and interaction contract BEFORE it is built. engineering-team/senior-frontend covers React/Next implementation patterns; this is the spec that precedes them."
attribution:
  upstream: "plugin87/ux-ui-agent-skills"
  url: "https://github.com/plugin87/ux-ui-agent-skills"
  license: "MIT"
  note: "The eight-state component contract and the anatomy/variants/states/tokens spec shape derive from this project. The ARIA pattern data, the static auditor, and the references are additions."
---

# Component Spec

> Most component bugs are not wrong colours. They are **missing states** — and the missing
> ones are always the invisible ones: focus, disabled, loading, error.

## The eight states

Every variant of every component needs a defined appearance *and* behaviour in all eight:

| State | Why it is missed | Non-colour signal required |
|---|---|---|
| **default** | never missed | — |
| **hover** | never missed | background or border shift |
| **focus** | invisible with a mouse | ring at >= 3:1 (WCAG 1.4.11) |
| **active** | too brief to notice in review | depress / scale / darken |
| **disabled** | designed, rarely specified | opacity **and** cursor **and** no hover |
| **loading** | added late, in code | spinner/skeleton **and** `aria-busy="true"` |
| **selected** | conflated with focus and active | persistent marker + `aria-selected` / `aria-current` |
| **error** | designed as red only | icon + message + `aria-invalid` + `aria-describedby` |

Four are **required** for any interactive component: default, focus, disabled, loading.
The rest are required when the component can enter them.

`state_matrix.py` prints the matrix and the cell count. A three-variant button is 24 cells —
that number is the point: it is why components are under-specified.

## Hard rules

1. **Colour is never the only signal.** WCAG 1.4.1. Every state carries a second cue —
   shape, icon, text, weight, or position.
2. **Focus is not hover.** `:focus-visible`, not `:focus`, so a mouse click does not paint a
   ring while keyboard focus still does. Never `outline: none` without a replacement.
3. **Hover always has a keyboard and touch equivalent.** Touch devices have no hover; a
   hover-only affordance simply does not exist there.
4. **Use the native element first.** `<button>`, `<a href>`, `<input type="checkbox">`,
   `<dialog>`, `<details>`. Every ARIA role you add is behaviour you now have to implement
   and test yourself.
5. **Loading announces.** A spinner is invisible to a screen reader. `aria-busy="true"` or a
   live region.
6. **Modal focus is trapped on open and restored on close.** Not restoring focus is the most
   common dialog bug and it strands the user at the top of the document.
7. **The spec precedes the code.** If the state matrix is not filled in, the component is not
   specified — it is being discovered during implementation, which is where the missing
   states come from.

## Workflow

### Step 1 — Generate the matrix

```bash
python3 scripts/state_matrix.py --component combobox --variants default,inline
```

Prints all eight states with their token slots, plus the matching WAI-ARIA pattern:
required roles, attributes, the full keyboard map, focus behaviour, and the pitfall that
most often breaks that pattern.

```bash
python3 scripts/state_matrix.py --list-patterns
```

15 patterns covered: button, link, checkbox, switch, radio, tabs, accordion, modal,
tooltip, combobox, menu, table, toast, drawer, pagination.

### Step 2 — Map tokens, do not invent values

Each cell references a component-tier token
(`button.primary.hover.bg`), which aliases a semantic token. If the token does not exist,
add it in `design-tokens` — do not hardcode the value here.

### Step 3 — Write the anatomy

Name every part (container, leading icon, label, trailing icon, indicator) and say which
are optional. This is what makes two implementations of "the same" component actually the
same.

### Step 4 — Implement, then audit

```bash
python3 scripts/component_audit.py --path src/components/Button --strict
```

Zero HIGH findings is the gate.

### Step 5 — Walk it with a keyboard

The auditor is static. Tab to it, activate it, escape from it, and try it with a screen
reader. Every pattern's `keyboard` map from step 1 is the checklist.

## Forcing-question library

1. **"Which of the eight states can this component actually enter?"**
   *Recommended:* enumerate before designing. *Why:* undesigned states get invented in
   code. (plugin87, *ux-ui-agent-skills*.)

2. **"Is there a native element that already does this?"**
   *Recommended:* use it. *Why:* every ARIA role is behaviour you now own.
   (W3C, *Using ARIA* — first rule of ARIA.)

3. **"How does a keyboard user operate this, key by key?"**
   *Recommended:* copy the APG keymap for the pattern. *Why:* invented keymaps fail user
   expectations even when they technically work. (W3C, *ARIA APG*.)

4. **"What does this look like when it is loading, and what does it announce?"**
   *Recommended:* skeleton plus `aria-busy`. *Why:* a spinner is silent.
   (WCAG 4.1.3 Status Messages.)

5. **"If the user cannot see colour, can they still tell the states apart?"**
   *Recommended:* add a shape or icon. *Why:* WCAG 1.4.1, and roughly 1 in 12 men has some
   colour vision deficiency. (W3C, *WCAG 2.2* §1.4.1.)

6. **"What is the smallest touch target here?"**
   *Recommended:* 24×24 CSS px minimum. *Why:* WCAG 2.5.8 Target Size (Minimum), AA in 2.2.
   (W3C, *WCAG 2.2* §2.5.8.)

## Scripts

| Script | Purpose | Gate |
|---|---|---|
| `scripts/state_matrix.py` | 8-state × variant matrix + ARIA contract | exit 2 = bad input |
| `scripts/component_audit.py` | 13 static contract checks on source | exit 5 = HIGH under `--strict` |
| `scripts/aria_patterns.py` | WAI-ARIA data for 15 patterns (imported) | — |

Stdlib-only; `--help`, `--sample`, `--json` on both runnable scripts.

## References

- `references/eight_state_contract.md` — each state, its failure mode, its semantics.
- `references/aria_pattern_canon.md` — native-first, the five rules of ARIA, keymaps.
- `references/component_anatomy.md` — anatomy, variants, and API-surface discipline.

## Upstream and downstream

Inherits tokens from **`design-tokens`**. Hand the specced component to
**`web-motion`** for its transition behaviour, and to `engineering-team/a11y-audit` once
it ships.
