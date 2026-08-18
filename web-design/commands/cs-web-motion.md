---
description: Plan web motion by intent — durations, easings, compositor-safe properties, and the mandatory prefers-reduced-motion fallback — then audit for jank, autoplay, scroll-jacking, and vestibular risk. Use when adding or reviewing animation, transitions, scroll effects, or page transitions, or when motion feels janky.
argument-hint: "[--intent enter|exit|feedback|transition|attention|progress|reveal|parallax|ambient] [--audit ./src]"
---

# /cs:web-motion — Motion with a purpose

## Step 1 — Set the profile from the anchor

```bash
python3 web-design/skills/web-motion/scripts/motion_tokens.py --profile restrained
python3 web-design/skills/web-motion/scripts/motion_tokens.py --list
```

`restrained` (Swiss, Industrial, Lo-Fi) · `standard` (Organic, Brutalist) ·
`expressive` (Aurora, Retro-Futuristic, Chaotic). Emits duration + easing tokens and the
reduced-motion block.

## Step 2 — Plan each animation

```bash
python3 web-design/skills/web-motion/scripts/motion_plan.py --intent enter --travel large
```

Exit 4 = the intent is decorative (`parallax`, `ambient`). Justify it or cut it. The
reduced-motion fallback is part of the output, not a follow-up ticket.

## Step 3 — Audit

```bash
python3 web-design/skills/web-motion/scripts/motion_audit.py --path ./src --strict
```

Zero HIGH findings: no layout-property animation, no missing `prefers-reduced-motion`, no
autoplay without a control, no scroll-jacking.

## The two failure modes

**Jank** — only `transform` and `opacity` are compositor-safe. Everything else costs layout
or paint per frame.

**Harm** — reduced motion means *reduced*, not *slower*. Fade instead of slide; cut instead
of cross-fade; freeze ambient motion.
