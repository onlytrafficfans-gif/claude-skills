---
description: Specify a UI component completely before building it — anatomy, variants, the eight interactive states, token mapping, and the WAI-ARIA keyboard and role contract — then audit the implementation for removed focus rings, hover-only affordances, and missing accessible names. Use for any reusable element, or when a component looks right but breaks on keyboard.
argument-hint: "<component name> [--variants a,b,c] [--audit path/]"
---

# /cs:component-spec — The eight-state contract

## Step 1 — Generate the matrix

```bash
python3 web-design/skills/component-spec/scripts/state_matrix.py --component $ARGUMENTS --variants primary,secondary
python3 web-design/skills/component-spec/scripts/state_matrix.py --list-patterns
```

Eight states — default, hover, focus, active, disabled, loading, selected, error — each with
a token slot and a required non-colour signal. Plus the matching WAI-ARIA pattern: roles,
attributes, the full keyboard map, focus behaviour, and the pitfall that most often breaks it.

15 patterns covered: button, link, checkbox, switch, radio, tabs, accordion, modal, tooltip,
combobox, menu, table, toast, drawer, pagination.

## Step 2 — Map tokens, do not invent values

Each cell references a component-tier token. Missing token → add it in `/cs:design-tokens`,
never hardcode it here.

## Step 3 — Audit the implementation

```bash
python3 web-design/skills/component-spec/scripts/component_audit.py --path src/components/X --strict
```

Zero HIGH findings is the gate.

## Step 4 — Walk it with a keyboard

The auditor is static. Tab to it, activate it, escape from it. The pattern's keyboard map
from step 1 is your checklist.

## Non-negotiables

Native element first. `:focus-visible`, never bare `outline: none`. Hover always has a
keyboard and touch equivalent. Loading announces via `aria-busy`. Colour is never the only
signal.
