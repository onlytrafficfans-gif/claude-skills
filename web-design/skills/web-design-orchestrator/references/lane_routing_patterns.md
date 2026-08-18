# Lane Routing Patterns

## The scoring model

`brief_classifier.py` scores each of the five lanes over a free-text brief:

- **Strong signal = 2 points.** Terms that only appear when that lane is genuinely the
  subject ("dtcg", "scrolltrigger", "cls", "brutalist", "combobox").
- **Weak signal = 1 point.** Terms that appear across lanes ("contrast", "hover",
  "palette", "smooth").

This asymmetry matters: "contrast" alone should never route to `design-tokens`, but
"contrast" plus "dtcg" should.

## The routing rule

```
ROUTE  when  winner >= 3  AND  (runner_up == 0  OR  winner >= 2 * runner_up)
ASK    otherwise
```

Two conditions, both required. The absolute floor (`>= 3`) prevents routing on a single
weak term. The ratio test prevents routing on a brief that genuinely spans two lanes —
"our design tokens are inconsistent and the site feels sluggish" is two pieces of work,
and pretending it is one produces a partial answer to both.

The same rule is used by `markdown-html-orchestrator`, deliberately: one routing model
across the repo is easier to reason about than five tuned ones.

## Never silently chain

An orchestrator that routes AESTHETIC → then quietly also runs TOKENS → then COMPONENT
produces a large artifact nobody agreed to. Three failure modes follow:

1. The user cannot tell which decisions were theirs and which were assumed.
2. An error in lane one is amplified through lanes two and three before anyone sees it.
3. Review becomes all-or-nothing, so it does not happen.

The rule: **route to one lane, announce the reason, stop.** The second lane is a new
decision the user makes.

The exception is a dependency *warning* — surfacing that `component-spec` needs
`design-tokens` is information, not a hand-off.

## When ASK fires, ask well

A good routing question has three parts:

1. The recommendation, stated first ("Start with `aesthetic-direction`").
2. The reason, in one clause ("it is the upstream decision the others inherit").
3. The alternative, named ("or `design-tokens` if the palette is already settled").

A bad routing question is an open menu. The recommendation is the value being added.

## Dependency ordering

`design_sequence.py` encodes one claim: the five lanes form a chain, and working
downstream of an undecided upstream lane is the dominant source of rework in design
systems work.

Two legitimate responses when the tool warns:

- **Settle the upstream lane first.** Preferred when it is cheap.
- **Write the assumption down.** Legitimate when the upstream decision is blocked. "We
  are assuming a dark, low-chroma anchor" in the brief means the eventual conflict is
  visible instead of discovered.

What is not legitimate is proceeding with the assumption held only in the executor's head.

## Sources

1. Ilm-Alan, *frontend-design* (MIT) — commit to one anchor; hybrid drift is the failure
   mode. <https://github.com/Ilm-Alan/frontend-design>
2. plugin87, *ux-ui-agent-skills* (MIT) — the token → component → code lane decomposition.
   <https://github.com/plugin87/ux-ui-agent-skills>
3. Brad Frost, *Atomic Design* — hierarchy of design decisions and the cost of inverting
   it. <https://atomicdesign.bradfrost.com/>
4. Nathan Curtis, *Design Systems: Governance* — sequencing and ownership of decisions.
   <https://medium.com/eightshapes-llc>
5. Thariq Shihipar, *Claude Code HTML output* (Medium, 2026) — the routing-transparency
   argument reused from `markdown-html-orchestrator`.
6. Matt Pocock, *grill-with-docs* — recommendation-first questioning.
7. W3C, *WCAG 2.2* — why the accessibility constraint belongs in the token lane rather
   than as a late audit. <https://www.w3.org/TR/WCAG22/>
