# LCP / CLS / INP Playbook

Fixes per metric, ordered by yield-per-effort. Work top-down and re-measure — the ordering
holds often enough to be a default, not always.

---

## LCP

### 1. Identify the actual LCP element
DevTools → Performance → the LCP marker, or the `web-vitals` library's attribution build.
Teams routinely optimise an image that is not the LCP element. Ten minutes here saves days.

### 2. Never lazy-load it
`loading="lazy"` on the hero delays discovery by a full round trip. Use
`fetchpriority="high"`, and lazy-load only what is below the fold.

### 3. Preload it
```html
<link rel="preload" as="image" href="/hero.avif" fetchpriority="high">
```
This attacks *resource load delay* — usually the largest component of a bad LCP, and the
one image compression does nothing for.

### 4. Fix TTFB first if it is over ~0.8s
TTFB is a hard floor. Edge caching, faster origin, fewer redirect hops. No front-end work
gets underneath it.

### 5. Remove render-blocking resources ahead of it
Inline critical CSS; `defer` scripts; async non-critical stylesheets with
`media="print" onload="this.media='all'"`.

### 6. Serve the right bytes
AVIF or WebP with a fallback, `srcset` + `sizes` so mobile does not download the desktop
file, and correct dimensions so nothing is scaled down after transfer.

### 7. Question client-side rendering
If the LCP element only exists after hydration, LCP is bounded by your JS bundle. SSR,
static generation, or streaming moves it earlier by construction.

---

## CLS

### 1. Dimensions on every image and embed
```html
<img src="/photo.jpg" width="1200" height="800" alt="…">
```
Set them even when CSS resizes the image — the browser uses the ratio to reserve space.
`aspect-ratio` in CSS works too. This alone fixes most CLS.

### 2. Reserve space for injected content
Consent banners, promo bars, ads, "you have unread messages" strips. Either render a
placeholder of the right height, or overlay rather than push.

### 3. Match font fallback metrics
The FOUT shift happens because the fallback and the web font have different metrics. Fix
with `size-adjust`, `ascent-override`, and `descent-override` on a local fallback
`@font-face`, or use `font-display: optional` where a swap is not worth the shift.

### 4. Animate transform, never layout
`transform: translate()`, not `top`/`margin`. See `web-motion`.

### 5. Skeletons that match
A skeleton whose dimensions differ from the loaded content shifts twice instead of once.

### 6. Beware `min-height: 100vh` on mobile
The dynamic browser chrome changes viewport height mid-scroll. `dvh`/`svh`/`lvh` units
exist for exactly this.

---

## INP

### 1. Find the long tasks
DevTools → Performance, interact, look for tasks > 50ms. Everything below follows from
what you find.

### 2. Break up long tasks
```js
if (navigator.scheduling?.isInputPending?.()) await scheduler.yield();
```
Yielding lets a queued interaction run between chunks. Even naive `setTimeout(…, 0)`
chunking helps.

### 3. Defer and audit third parties
Usually the single largest contributor. `async`/`defer`, facade heavy embeds, and drop what
does not earn its cost.

### 4. Cut the work in event handlers
Debounce expensive work; do the visual update first and the bookkeeping after; move heavy
computation to a Web Worker.

### 5. Reduce re-render scope
In React: memoise, split context, keep input state local. A keystroke that re-renders a
large tree is a classic INP failure.

### 6. Update visually before doing the work
Paint the state change, then compute. Perceived responsiveness is what INP measures.

### 7. Reconsider hydration
Islands, partial hydration, or server components. Hydration competes directly with the
user's first interaction, which is exactly the interaction INP tends to catch.

---

## Order of operations

When all three are failing, start with **CLS** — it is usually the cheapest fix with the
most visible improvement, and image dimensions are mechanical. Then **LCP**, which is
mostly discovery and priority. Then **INP**, which is genuine engineering work.

## Sources

1. Google, *Optimize LCP* — <https://web.dev/articles/optimize-lcp>
2. Google, *Optimize CLS* — <https://web.dev/articles/optimize-cls>
3. Google, *Optimize INP* — <https://web.dev/articles/optimize-inp>
4. Google, *Optimize long tasks* — <https://web.dev/articles/optimize-long-tasks>
5. Katie Hempenius, *Prevent layout shifting and flashes of invisible text* —
   <https://web.dev/articles/preload-optional-fonts>
6. Malte Ubl, *fetchpriority and resource loading priorities* —
   <https://web.dev/articles/fetch-priority>
7. Google, *web-vitals JS library* (attribution build) —
   <https://github.com/GoogleChrome/web-vitals>
