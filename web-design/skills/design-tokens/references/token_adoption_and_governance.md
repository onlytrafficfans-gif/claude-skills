# Token Adoption and Governance

A token system's technical design is the easy half. The hard half is that it only pays off
at high adoption, and adoption is a social problem with a technical enforcement mechanism.

## The adoption cliff

Token value is non-linear in adoption:

- **< 50% adoption** — negative value. Two systems exist. Every change requires checking
  both, and the token file is a second source of truth that is frequently wrong.
- **50-90%** — break-even. Most changes are one edit; the remainder are surprises.
- **> 90%** — the promised value. A rebrand is an afternoon.

The implication: **a partially adopted token system is worse than none.** Either drive to
high adoption or do not start. This is the argument for a hardcode budget with a ratchet
rather than a launch announcement.

## The ratchet

1. Run `hardcode_linter.py --path ./src` and record today's count — say 412.
2. Set the CI gate to `--max-violations 412`. It passes today.
3. Lower the number whenever it drops. New code cannot add violations, because the budget
   is already exactly at the current count.
4. New directories get `--max-violations 0` from day one.

This works where a big-bang migration does not, because it never blocks a feature and never
requires anyone to schedule "token adoption work".

## The escape hatch, and why it must exist

`/* tokens: allow */` on a line suppresses the linter. Systems without an escape hatch get
disabled entirely the first time they block something urgent.

Legitimate uses: vendored third-party CSS, a one-off marketing page with its own art
direction, a genuinely unique value with no reasonable token. Each should carry a comment
saying which.

Review the allow markers quarterly. A rising count is the signal that the token set is
missing a category, not that developers are cheating.

## Ownership

A token set with no named owner drifts within one quarter. The owner's job is small but
non-optional:

- Approve additions to the **primitive** tier (rare; should require a real reason).
- Approve additions to the **semantic** tier (occasional; the interesting decisions).
- Let the component tier grow freely — that is where teams need autonomy.
- Deprecate, with a migration path and a date. Never delete without one.

Deprecation without a path is how teams learn to ignore the system.

## Figma / code drift

Where designers work in Figma Variables and engineers work in a DTCG file, the two diverge
unless one is generated from the other. Pick a direction and automate it. "We keep them in
sync manually" is a statement about the past, not the future.

If they must diverge temporarily, make the drift *visible* — a CI job that diffs the two
and reports, without blocking, is far better than discovering it in a design review.

## What to measure

- **Adoption**: hardcode violations per KLOC, trending down.
- **Coverage**: proportion of components using component-tier tokens.
- **Contrast**: pairs passing the gate, in both themes — should be 100% and stay there.
- **Change cost**: how many files change when a brand colour changes. The target is one.

That last one is the only metric that matters to anyone outside the design-systems team,
and it is worth measuring literally once a year by actually doing it.

## Sources

1. Nathan Curtis, *Design Systems: Governance* —
   <https://medium.com/eightshapes-llc/team-models-for-scaling-a-design-system-2cf9d03be6a0>
2. plugin87, *ux-ui-agent-skills* (MIT) — CI gates and lint-hardcodes as the adoption
   mechanism. <https://github.com/plugin87/ux-ui-agent-skills>
3. Brad Frost, *Design System Governance* — <https://bradfrost.com/blog/post/design-system-governance/>
4. Steve Souders, *High Performance Web Sites* — the budget-with-a-ratchet pattern, applied
   originally to page weight.
5. Jina Anne, *Design Tokens: Beyond Colors* (Clarity conference talks) —
   <https://clarityconf.com/>
6. Figma, *Variables and design tokens* documentation —
   <https://help.figma.com/hc/en-us/articles/15339657135383>
7. Google, *Material Design 3 token governance* —
   <https://m3.material.io/foundations/design-tokens/overview>
