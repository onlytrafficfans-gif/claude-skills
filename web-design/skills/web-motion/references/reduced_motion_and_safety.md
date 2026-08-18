# Reduced Motion and Vestibular Safety

## What is actually at stake

Vestibular disorders — including vertigo, Ménière's disease, and persistent postural
perceptual dizziness — affect a substantial share of adults. For someone with one,
large-scale screen motion can cause genuine nausea, disorientation, and migraine, lasting
well beyond the page visit.

This is not a preference setting like dark mode. Parallax scrolling, large zoom
transitions, and full-screen movement are the reliable triggers, and they are exactly the
effects most often added for polish.

## `prefers-reduced-motion`

The OS-level signal, exposed to CSS and JS. Users set it in system accessibility settings;
it is on far more often than most teams assume.

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

That blanket reset is a reasonable floor, but a blunt one. Better practice is
**reduce-first**: define the calm version as the default, and add motion inside
`@media (prefers-reduced-motion: no-preference)`. Motion then never ships to someone who
asked not to receive it, including in browsers that mishandle the reset.

In JS:

```js
const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
if (!reduce.matches) { /* run the animation */ }
reduce.addEventListener('change', handleChange); // it can change mid-session
```

Note that GSAP (`gsap.matchMedia()`), Framer Motion (`useReducedMotion()`), and React Spring
all expose helpers — but none of them opt out by default. You have to ask.

## Reduced means reduced, not slower

The most common mistake is halving durations. That does not help: the *movement* is the
trigger, not its speed.

| Instead of | Under reduced motion |
|---|---|
| Slide in from the right | Fade in, no movement |
| Scale up from 0.8 | Fade in at full size |
| Parallax layers | Static layers |
| Scroll-triggered reveal | Content visible immediately |
| Cross-fade page transition | Instant cut |
| Looping ambient gradient | Frozen on frame one |
| Autoplaying background video | Poster image |

**Opacity is safe.** Movement, scaling, and rotation are not. When in doubt, fade.

Keep: loading indicators (users need to know work is happening), and sub-100ms feedback on
press — removing that makes controls feel broken, and it carries no vestibular risk.

## The WCAG requirements

- **2.3.3 Animation from Interactions (AAA)** — motion triggered by interaction can be
  disabled unless essential. AAA formally, but it is the criterion that names the harm, and
  the `prefers-reduced-motion` implementation is cheap.
- **2.2.2 Pause, Stop, Hide (A)** — anything moving, blinking, or auto-updating for more
  than 5 seconds needs a pause/stop/hide mechanism. Carousels, marquees, ambient
  backgrounds, autoplaying video. Loading indicators are exempt.
- **2.3.1 Three Flashes or Below Threshold (A)** — nothing flashes more than three times per
  second. This one is seizure safety, and it is non-negotiable.
- **1.4.1 Use of Color / non-text cues** — motion must not be the *only* way a change is
  communicated. Someone with reduced motion on must still learn what happened.

## Scroll behaviour

`scroll-behavior: smooth` is a frequent oversight: it applies to anchor jumps and
`scrollIntoView`, and a long smooth scroll across a full page is a real trigger. Reset it to
`auto` under reduced motion — the snippet above does.

Scroll-jacking is worse and never solved by reduced motion. It breaks find-in-page,
keyboard paging (Space/PageDown), screen-reader reading order, and trackpad momentum. The
legitimate uses are far rarer than their frequency suggests.

## Testing

- **macOS:** System Settings → Accessibility → Display → Reduce motion
- **iOS:** Settings → Accessibility → Motion → Reduce Motion
- **Windows:** Settings → Accessibility → Visual effects → Animation effects
- **Android:** Settings → Accessibility → Remove animations
- **Chrome DevTools:** Rendering panel → Emulate CSS media feature
  `prefers-reduced-motion`

Test with it **on**, not just off. The reduced path is a real code path and it breaks like
any other — most often by leaving elements stuck at `opacity: 0` because the animation that
was going to reveal them never ran.

## Sources

1. W3C, *WCAG 2.2* §2.3.3 Animation from Interactions —
   <https://www.w3.org/TR/WCAG22/#animation-from-interactions>
2. W3C, *WCAG 2.2* §2.2.2 Pause, Stop, Hide —
   <https://www.w3.org/TR/WCAG22/#pause-stop-hide>
3. Val Head, *Designing Safer Web Animation For Motion Sensitivity*, A List Apart —
   <https://alistapart.com/article/designing-safer-web-animation-for-motion-sensitivity/>
4. MDN, *`prefers-reduced-motion`* —
   <https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion>
5. Eric Bailey, *Revisiting prefers-reduced-motion*, CSS-Tricks —
   <https://css-tricks.com/revisiting-prefers-reduced-motion-the-reduced-motion-media-query/>
6. Vestibular Disorders Association — prevalence and symptom background.
   <https://vestibular.org/>
7. WebAIM, *Seizure and vestibular disorders* —
   <https://webaim.org/articles/seizure/>
