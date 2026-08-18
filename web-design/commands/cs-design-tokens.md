---
description: Build and enforce a DTCG three-tier design-token system (primitive / semantic / component) with a WCAG 2.2 contrast gate and a hardcode budget for CI. Use when design values are inconsistent, when adding dark mode or multi-brand theming, or when a rebrand would currently be a find-and-replace.
argument-hint: "[path/to/tokens.json] [--src ./src]"
---

# /cs:design-tokens — DTCG tiers, gated

## Step 1 — Validate structure

```bash
python3 web-design/skills/design-tokens/scripts/token_validator.py --file tokens.json
```

Exit 3 = errors: dangling alias, upward alias (a tier referencing a higher one), or an
alias cycle. Fix before anything else. Warnings flag tier skips — a component token
referencing a primitive directly opts that component out of theming.

## Step 2 — Gate contrast

```bash
python3 web-design/skills/design-tokens/scripts/contrast_gate.py --file contrast-pairs.json
python3 web-design/skills/design-tokens/scripts/contrast_gate.py --pair '#6b7280,#ffffff,body'
```

Check body, muted, link, accent-on-accent, focus ring (`ui`, 3:1) and each feedback colour —
**in both themes**. Failures print the nearest passing foreground.

## Step 3 — Enforce adoption

```bash
python3 web-design/skills/design-tokens/scripts/hardcode_linter.py --path ./src --max-violations 0
```

Legacy code: set the budget to today's count and ratchet down. New code: budget 0.

## The rule that does the work

Aliases point **downward only, one tier at a time**: component → semantic → primitive. When
that holds, a rebrand is one edit.
