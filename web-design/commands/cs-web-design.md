---
description: Route a website design brief to the right lane — aesthetic-direction, design-tokens, component-spec, web-motion, or core-web-vitals — after gating the brief on specificity and ordering the lanes by dependency. Use for any "make this site look/feel/perform better" request that spans more than one concern, or when you are not sure which lane owns it.
argument-hint: "<brief text | path/to/brief.md>"
---

# /cs:web-design — Web design router

## Step 1 — Gate the brief

```bash
python3 web-design/skills/web-design-orchestrator/scripts/brief_readiness.py --brief "$ARGUMENTS"
```

Exit 3 = REFUSE. Ask the printed `ASK THIS ONE FIRST` question and **stop**. One question
per turn, with your recommended answer stated first. Do not proceed on a guessed audience.

## Step 2 — Classify

```bash
python3 web-design/skills/web-design-orchestrator/scripts/brief_classifier.py --brief "$ARGUMENTS"
```

- `ROUTE` — state the lane and the reason, then invoke that skill.
- `ASK` — the brief spans two lanes. Put the choice to the user, recommendation first.

## Step 3 — Order the work

```bash
python3 web-design/skills/web-design-orchestrator/scripts/design_sequence.py --want <lanes> --decided <lanes>
```

`REORDER-OR-ASSUME` means a lane sits downstream of something undecided. Settle it, or get
the assumption written into the brief.

## Step 4 — Hand off, once

Name the skill, the reason, and what it inherits. Then stop. **Never silently chain lanes.**

## The five lanes

| Lane | Skill | Question it owns |
|---|---|---|
| AESTHETIC | `aesthetic-direction` | What does it look like? |
| TOKENS | `design-tokens` | What are the named values? |
| COMPONENT | `component-spec` | Anatomy, states, a11y contract |
| MOTION | `web-motion` | What moves, and what does it cost? |
| VITALS | `core-web-vitals` | How fast and stable, in the field? |
