# Performance and Jank

## The rendering pipeline

Every frame the browser may need to do up to five things:

```
JavaScript -> Style -> Layout -> Paint -> Composite
```

At 60fps a frame budget is 16.7ms, and the browser needs part of that for itself — call it
~10ms of usable time. Which stages run depends entirely on **which property you animate**:

| Animating | Triggers | Cost |
|---|---|---|
| `transform` | Composite only | Cheapest. Can run off the main thread |
| `opacity` | Composite only | Cheapest |
| `background-color`, `color`, `box-shadow`, `border-radius`, `filter` | Paint + Composite | Moderate; scales with painted area |
| `width`, `height`, `top`, `left`, `margin`, `padding`, `font-size` | **Layout** + Paint + Composite | Most expensive; may reflow descendants and siblings |

Hence the rule: **animate `transform` and `opacity`; everything else is a short transition
on a small element.**

Common substitutions:

- moving → `transform: translate()`, not `top`/`left`
- resizing → `transform: scale()`, not `width`/`height`
- showing/hiding → `opacity` (+ `visibility` at the end), not `display`
- reordering → FLIP: measure First and Last, invert with a transform, Play

## Layer promotion, and its cost

`transform` and `opacity` are cheap because the element gets its own compositor layer. But
each layer costs GPU memory, and too many is its own problem — especially on mid-range
Android.

- Use `will-change` **just before** the animation and remove it after. Leaving
  `will-change: transform` on every card permanently promotes them all.
- `will-change: all` or long property lists defeat the purpose entirely.
- The old `translateZ(0)` hack still works but is less precise than `will-change`.

## Where jank actually comes from

Long frames during animation usually trace to one of four things:

1. **Animating a layout property.** The single most common cause.
2. **Layout thrashing** — reading a layout value (`offsetHeight`, `getBoundingClientRect`)
   after writing a style, in a loop. Each read forces a synchronous layout. Batch all reads,
   then all writes.
3. **Main-thread work during animation** — a fetch handler, a big render, hydration. The
   animation is fine; the thread is busy. Move work off the critical path.
4. **Scroll handlers doing real work.** Use `IntersectionObserver` for "is it visible" and
   scroll-driven animations (CSS `animation-timeline`) for scroll-linked motion — both run
   without a main-thread scroll listener.

## Measuring, not guessing

- **DevTools Performance panel**, CPU throttled 4-6×. Record the interaction. Long frames
  show as red; expand one and look for Layout or Paint entries.
- **Layers panel** shows what got promoted and how much memory it costs.
- **Paint flashing** (Rendering → Paint flashing) highlights repaints in green. A large
  green region during a small animation is the signal.
- **Test on a mid-range Android device.** A desktop with a discrete GPU will not reproduce
  what most of your users experience.

## Animation payload

Motion libraries are charged to load time on every visit:

| Library | Approx. gzipped |
|---|---|
| CSS transitions | 0 |
| Web Animations API | 0 (native) |
| Framer Motion (`motion` subset) | ~15-20KB |
| GSAP core | ~25KB (+ ~8KB ScrollTrigger) |
| React Spring | ~20KB |
| Lottie player | ~50KB+ (plus the JSON animation, often larger) |

That cost lands squarely on LCP. A 50KB Lottie for a loading spinner is a net loss. Lazy-load
animation libraries below the fold, and consider whether a CSS transition covers it.

## Sources

1. Paul Lewis & Paul Irish, *High Performance Animations*, web.dev —
   <https://web.dev/articles/animations-guide>
2. Google, *Rendering performance* — the pipeline and stage costs.
   <https://web.dev/articles/rendering-performance>
3. CSS Triggers — which properties trigger layout/paint/composite.
   <https://csstriggers.com/>
4. Paul Lewis, *Avoid large, complex layouts and layout thrashing* —
   <https://web.dev/articles/avoid-large-complex-layouts-and-layout-thrashing>
5. MDN, *`will-change`* — <https://developer.mozilla.org/en-US/docs/Web/CSS/will-change>
6. MDN, *CSS scroll-driven animations* —
   <https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_scroll-driven_animations>
7. Addy Osmani, *The Cost of JavaScript* — payload as a per-visit tax.
   <https://medium.com/dev-channel/the-cost-of-javascript-in-2018-7d8950fbb5d4>
