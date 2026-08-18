---
description: Interrogate a website design brief or plan one question at a time, Matt-Pocock style — each question with a recommended answer and a canon citation — until the brief is specific enough to produce something that is not generic. Use before starting design work, or when a brief feels thin but you cannot say why.
argument-hint: "<brief text | path/to/brief.md>"
---

# /cs:grill-web-design — One question at a time

## Rules

1. **One question per turn.** Never an intake form — they get abandoned.
2. **Recommendation first**, then the reason, then the citation.
3. **Highest weight first.** Run `brief_readiness.py` to get the ordering.
4. Stop when the brief scores READY, not when you run out of questions.

## Step 1 — Score it

```bash
python3 web-design/skills/web-design-orchestrator/scripts/brief_readiness.py --brief "$ARGUMENTS"
```

Six dimensions: audience (2), product truth (2), anti-reference (2), positive reference (1),
constraints (1), success (1). Threshold 5/9.

## The question bank

1. **"What must this NOT look like?"** → name a live site being rejected.
   *An anti-reference constrains harder than any positive one.* (Ilm-Alan, frontend-design.)
2. **"Who lands on this page, and what do they already believe?"** → one concrete person.
   *Register, density, and proof type all follow from the reader.* (NN/g, Personas.)
3. **"What real content must this carry?"** → paste the actual strings and numbers.
   *Layouts designed around placeholders break on arrival.* (McGrane, Content Strategy for Mobile.)
4. **"What is the one thing a stranger should remember?"** → the anchor's differentiator.
   *Consistency without a differentiator is merely inoffensive.* (Bierut.)
5. **"Is there an existing design system, and is it authoritative?"** → extend, do not fork.
   *A second vocabulary costs more than an imperfect first.* (Curtis, Governance.)
6. **"What is the accessibility target, and is it contractual?"** → WCAG 2.2 AA floor.
   *Contrast and focus are cheap up front, expensive to retrofit.* (W3C, WCAG 2.2.)
7. **"What is the performance budget, and who enforces it?"** → name a person and a CI gate.
   *An unenforced budget is a preference.* (Kadlec, Performance Budgets.)

## Finish

When READY, run `/cs:web-design` to route.
