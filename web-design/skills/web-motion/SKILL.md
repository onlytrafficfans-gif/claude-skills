---
name: web-motion
description: "Design web motion that serves the interface rather than performing for it — a motion token scale (durations and easings), an intent-driven plan for each animation, compositor-safe property choices, and mandatory prefers-reduced-motion handling. Use when adding or reviewing animation, transitions, scroll effects, page transitions, micro-interactions, parallax, reveals, or hover effects; when choosing between CSS transitions, the Web Animations API, GSAP/ScrollTrigger, Framer Motion, or Lottie; when animation feels janky or sluggish; or when motion needs to pass accessibility review. Also use to audit existing code for layout-triggering animations, autoplay media, scroll-jacking, and missing reduced-motion support."
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "Path B (direct conversion) from freshtechbro/claudedesignskills (MIT)"
  distinct_from: "marketing/landing ships GSAP animations inside a generated landing page. THIS skill decides what should move, how fast, with which properties, and what happens under reduced-motion — for any web surface. engineering/performance-profiler profiles application code, not frame budgets."
attribution:
  upstream: "freshtechbro/claudedesignskills"
  url: "https://github.com/freshtechbro/claudedesignskills"
  license: "MIT"
  note: "The web-motion library landscape (GSAP/ScrollTrigger, Framer Motion, React Spring, Lottie, Locomotive Scroll, Barba.js) and the scroll-driven interaction patterns derive from this project. The motion token scale, intent planner, jank/vestibular auditor, and references are additions."
---

# Web Motion

> Motion is specified when you can say what it is **for**. "It looks nicer with a fade" is
> not a purpose — it is a cost with no stated benefit.

## The two failure modes

Every motion problem is one of these, and they are independent:

1. **Jank** — animating a property the compositor cannot handle. Only `transform` and
   `opacity` avoid layout or paint on every frame. Animating `width`, `top`, `margin` or
   `box-shadow` at 60fps means the main thread does work 60 times a second.
2. **Harm** — motion that cannot be turned off. Vestibular disorders affect a meaningful
   share of users; parallax and large scroll-linked movement are reliable triggers. This is
   a WCAG requirement (2.3.3), not a nicety.

`motion_audit.py` checks both.

## Hard rules

1. **`transform` and `opacity` only, for anything continuous.** Everything else is a
   short transition on a small element, or a bug.
2. **`prefers-reduced-motion` is not optional.** Every animation ships with its reduced
   fallback defined at the same time — the fallback is an output of the plan, not a
   follow-up ticket.
3. **Reduced-motion means *reduced*, not *slower*.** Fade instead of slide. Cut instead of
   cross-fade. Freeze ambient motion. Shortening a parallax does not make it safe.
4. **Exits are faster than entrances.** Roughly 2:3. Waiting for something to leave is pure
   cost; watching something arrive carries information.
5. **Durations come from tokens.** Ad-hoc `240ms` scattered through a codebase is how an
   interface starts feeling assembled by different people — because it was.
6. **Never gate content behind a scroll animation.** Content must be in the DOM and visible
   without JS. A reveal that fails leaves a blank page.
7. **No scroll-jacking.** It breaks find-in-page, keyboard paging, screen readers, and
   trackpad momentum. The exceptions are rarer than they look.

## Workflow

### Step 1 — Set the motion profile from the anchor

```bash
python3 scripts/motion_tokens.py --profile restrained
```

Three profiles, mapped to the aesthetic anchors: `restrained` (Swiss, Industrial, Lo-Fi),
`standard` (Organic, Brutalist), `expressive` (Aurora, Retro-Futuristic, Chaotic). Emits
seven duration tokens, five easing tokens, and the reduced-motion block.

### Step 2 — Plan each animation by intent

```bash
python3 scripts/motion_plan.py --intent enter --travel large
```

Nine intents. Seven are functional; `parallax` and `ambient` are marked decorative and exit
`4` — that is a prompt to justify them or cut them, not a blocker.

Output includes the compositor-safe properties, the duration and easing tokens, the CSS,
and the reduced-motion fallback.

### Step 3 — Implement with the lightest script that works

| Need | Reach for |
|---|---|
| State transitions, hover, focus | CSS `transition` |
| Keyframed, sequenced, interruptible | Web Animations API |
| Complex timelines, scroll-linked | GSAP + ScrollTrigger |
| React component enter/exit, gestures, layout | Framer Motion |
| Physics-based, interruptible drags | React Spring |
| Designer-authored vector animation | Lottie (check payload size) |
| Same-document view changes | View Transitions API |

Do not add 40KB of animation library for a fade. Most component motion is a CSS transition.

### Step 4 — Audit

```bash
python3 scripts/motion_audit.py --path ./src --strict
```

Zero HIGH findings is the gate: no layout-property animation, no missing reduced-motion,
no autoplay without control, no scroll-jacking.

### Step 5 — Verify in the browser

DevTools Performance panel, CPU throttled 4-6×. Look for long frames and "Recalculate
Style"/"Layout" entries during animation. If they appear, you are animating the wrong
property.

## Forcing-question library

1. **"What does this motion tell the user that a cut would not?"**
   *Recommended:* if there is no answer, cut it. *Why:* motion has a cost in attention,
   frames, and accessibility. (Val Head, *Designing Interface Animation*.)

2. **"What happens under `prefers-reduced-motion: reduce`?"**
   *Recommended:* define it now, in the same commit. *Why:* WCAG 2.3.3, and retrofitting it
   means revisiting every animation. (W3C, *WCAG 2.2* §2.3.3.)

3. **"Which properties does it animate?"**
   *Recommended:* `transform` and `opacity`. *Why:* everything else costs layout or paint
   per frame. (Paul Lewis, *High Performance Animations*.)

4. **"Is the content readable before the animation runs?"**
   *Recommended:* yes, always. *Why:* a reveal that fails leaves a blank page, and search
   engines and screen readers do not wait. (Google, *Rendering on the Web*.)

5. **"Can the user interrupt it?"**
   *Recommended:* yes. *Why:* motion that blocks input makes an interface feel slower than
   no motion at all. (Nielsen Norman Group, *Response Times*.)

6. **"Does this need a library, or is it a CSS transition?"**
   *Recommended:* CSS until it demonstrably is not enough. *Why:* the payload is charged to
   LCP on every visit. (See `core-web-vitals`.)

## Scripts

| Script | Purpose | Gate |
|---|---|---|
| `scripts/motion_tokens.py` | Duration + easing scale per profile, with reduced-motion block | exit 2 = unknown profile |
| `scripts/motion_plan.py` | Intent → properties, tokens, CSS, reduced fallback | exit 4 = decorative intent |
| `scripts/motion_audit.py` | 9 jank + vestibular + WCAG checks | exit 5 = HIGH under `--strict` |

Stdlib-only; `--help`, `--sample`, `--json` on all three.

## References

- `references/motion_principles.md` — purpose, duration, easing, choreography.
- `references/performance_and_jank.md` — the rendering pipeline and what each property costs.
- `references/reduced_motion_and_safety.md` — vestibular safety and the WCAG requirements.

## Upstream and downstream

Inherits the profile from **`aesthetic-direction`** and duration tokens from
**`design-tokens`**. Hand the animation payload cost to **`core-web-vitals`**.
