---
description: Commit a web surface to one of eight aesthetic anchors (Swiss, Industrial, Brutalist, Aurora Maximalism, Chaotic Maximalism, Retro-Futuristic, Organic, Lo-Fi), emit its exact CSS token block, and lint the result for the nine patterns that make pages read as generic. Use when a site looks templated, default, or AI-generated, or before writing UI code with no agreed visual direction.
argument-hint: "<brief text | path/to/brief.md> [--anchor <name>] [--lint <path>]"
---

# /cs:aesthetic — Commit to one anchor

## Step 1 — Pick

```bash
python3 web-design/skills/aesthetic-direction/scripts/anchor_picker.py --brief "$ARGUMENTS"
```

Exit 0 = COMMIT. **State the anchor and the rejected runner-up out loud.**
Exit 4 = tie or no signal. Ask the user which one they will commit to. **Never blend.**

## Step 2 — Take the tokens

```bash
python3 web-design/skills/aesthetic-direction/scripts/anchor_tokens.py --anchor <name>
python3 web-design/skills/aesthetic-direction/scripts/anchor_tokens.py --list
```

The values are the values. A radius on Swiss or a blur on a Brutalist shadow destroys the
anchor.

## Step 3 — Find the differentiator

Each anchor names one memorable move. Do that one thing visibly, or the page will be
consistent and forgettable.

## Step 4 — Lint before shipping

```bash
python3 web-design/skills/aesthetic-direction/scripts/slop_linter.py --path ./src --strict
```

Zero HIGH findings is the gate. MED findings usually mean the token layer is missing —
route to `/cs:design-tokens`.

## The eight anchors

`swiss` · `industrial` · `brutalist` · `aurora` · `chaotic` · `retro-futuristic` ·
`organic` · `lo-fi`

Derived from [Ilm-Alan/frontend-design](https://github.com/Ilm-Alan/frontend-design) (MIT).
