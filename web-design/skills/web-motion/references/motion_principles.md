# Motion Principles

## Motion has a job or it has no place

Functional motion does one of six things:

1. **Feedback** — confirms input registered.
2. **Continuity** — connects two states so the user keeps their place.
3. **Orientation** — shows where something came from or went.
4. **Attention** — points at a change the user did not cause.
5. **Progress** — shows work is happening.
6. **Expression** — carries brand personality.

Only the sixth is discretionary, and it is the one most often invoked to justify the other
five being absent. The question to ask of any animation is not "does this look good" but
"what does the user now know that a cut would not have told them".

## Duration: shorter than feels right

The most common mistake is animations that are too slow. Designers evaluate motion by
watching it once, deliberately. Users experience it hundreds of times while trying to do
something else.

| Range | Use |
|---|---|
| 50-100ms | Micro-feedback: press, hover, focus ring |
| 150-250ms | Most UI transitions. `200ms` is the workhorse |
| 300-400ms | Larger surfaces: modal, drawer, sheet |
| 400-600ms | Full-screen or page-level. Rarely correct |
| > 600ms | Almost always wrong outside of a deliberate showpiece |

Two adjustments:

- **Distance scales duration.** A tooltip travelling 8px and a sheet travelling 600px
  cannot share a duration. Same speed, different distance, different time.
- **Exits are faster than entrances**, roughly 2:3. Watching something arrive carries
  information; waiting for something to leave is pure delay.

## Easing describes physics

Linear motion reads as mechanical because nothing in the physical world starts and stops
instantly.

- **Ease-out** (fast start, slow finish) — entrances. The element arrives with authority
  and settles. This is the most useful curve in interface work.
- **Ease-in** (slow start, fast finish) — exits. It accelerates away.
- **Ease-in-out** — movement that starts and ends on screen.
- **Linear** — only for continuous motion: spinners, progress, marquees.
- **Overshoot / spring** — a confirming moment. Powerful and quickly tiresome; a small
  overshoot (1.02) reads as confidence, a large one (1.2) as a toy.

## Choreography

When several things move together, they need a relationship.

- **Stagger** — 20-50ms between items suggests a group arriving in order. Cap the total:
  ten items at 50ms is half a second of waiting. Beyond about four items, stagger the first
  few and bring the rest in together.
- **Shared axis** — related views should move along the same axis. Forward goes left,
  back goes right, consistently. Inconsistent direction is disorienting in a way users
  cannot articulate but do feel.
- **Hierarchy** — the important element leads. If everything moves at once with the same
  timing, motion communicates nothing.

## Interruptibility

Users change their minds mid-animation. A menu that must finish opening before it can close
feels broken.

- CSS transitions interrupt naturally — they animate from the current computed value.
- CSS keyframe animations do not; they restart.
- The Web Animations API and spring libraries handle interruption properly, which is the
  main reason to reach for them.

## The View Transitions API

`document.startViewTransition()` gives same-document (and now cross-document) transitions
with the browser handling the before/after snapshot. It removes most of the reason to reach
for a page-transition library. It degrades to an instant cut where unsupported, which is
the correct fallback.

Note it respects `prefers-reduced-motion` only if you write that yourself — the API does not
opt out for you.

## Sources

1. Val Head, *Designing Interface Animation* (Rosenfeld Media) — the purpose taxonomy and
   duration guidance.
2. Material Design 3, *Motion* — duration and easing scales.
   <https://m3.material.io/styles/motion/overview>
3. Apple, *Human Interface Guidelines: Motion* —
   <https://developer.apple.com/design/human-interface-guidelines/motion>
4. IBM Carbon Design System, *Motion* — the productive/expressive split.
   <https://carbondesignsystem.com/guidelines/motion/overview/>
5. Nielsen Norman Group, *Response Times: The 3 Important Limits* —
   <https://www.nngroup.com/articles/response-times-3-important-limits/>
6. MDN, *View Transitions API* —
   <https://developer.mozilla.org/en-US/docs/Web/API/View_Transitions_API>
7. freshtechbro, *claudedesignskills* (MIT) — the animation library landscape.
   <https://github.com/freshtechbro/claudedesignskills>
