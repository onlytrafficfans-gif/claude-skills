# Core Web Vitals Canon

## Why these three

Google settled on three metrics covering three distinct user experiences: **is it there
yet** (LCP), **does it respond** (INP), and **does it hold still** (CLS). They correlate
with real user behaviour better than the composite scores that preceded them, and they are
measurable in the field via a browser API rather than only in a lab.

They are also a ranking signal, which is why they get budget. But the reason to care is
that they measure what users notice.

## LCP — Largest Contentful Paint

**What it measures:** the render time of the largest image or text block visible in the
viewport, relative to when the page started loading.

**Thresholds (p75):** good ≤ 2.5s, poor > 4.0s.

**What counts as the LCP element:** `<img>`, `<image>` in SVG, `<video>` poster,
background images loaded via `url()`, and block-level text elements. It can change during
load as larger elements appear — the final one is what counts.

**Decomposition** (from web.dev's LCP breakdown), which is the useful part:

1. **TTFB** — server response
2. **Resource load delay** — from TTFB until the LCP resource starts downloading
3. **Resource load duration** — the download itself
4. **Element render delay** — from download complete to painted

Most teams attack (3) by compressing the image, when the problem is usually (2): the
browser did not know about the image until it parsed a stylesheet or ran a script. Preload
and `fetchpriority="high"` attack (2), and that is where the wins usually are.

## INP — Interaction to Next Paint

**What it measures:** the latency from a user interaction (click, tap, keypress — not
scroll) to the next frame painted. Reported as roughly the worst interaction on the page.

**Thresholds (p75):** good ≤ 200ms, poor > 500ms.

INP replaced FID in March 2024. FID measured only *input delay* on the *first* interaction,
which made it easy to pass while feeling slow. INP measures the whole path — input delay,
processing, and presentation — across all interactions.

**Three components:**

1. **Input delay** — the main thread was busy when the user acted.
2. **Processing time** — your event handlers.
3. **Presentation delay** — rendering the resulting frame.

The most common cause is (1), and the most common source of (1) is third-party script.
Lighthouse cannot meaningfully measure INP because it does not interact — this metric
requires field data or manual DevTools interaction traces.

## CLS — Cumulative Layout Shift

**What it measures:** the sum of layout-shift scores for unexpected shifts, where each
score is `impact fraction × distance fraction`.

**Thresholds (p75):** good ≤ 0.10, poor > 0.25.

CLS is windowed: the score is the largest burst of shifts within a 5-second window (capped
at 1s gaps), not the sum over the entire session. This matters for long-lived SPAs — a
single bad interaction does not accumulate forever.

**Shifts within 500ms of a user interaction are excluded**, which is why opening an
accordion does not count against you.

**Causes, in descending frequency:**
1. Images and embeds without dimensions
2. Content injected above existing content — consent banners, promo bars, ads
3. Web fonts swapping with mismatched metrics
4. Animating layout properties instead of `transform`

## p75, and why it matters more than it sounds

All three thresholds are assessed at the 75th percentile of page loads. Consequences:

- The metric describes the experience of your *worse-off* users, not your typical ones. That
  is deliberate.
- A p75 failure usually means a device or network segment you are not testing on.
- Improving the median does nothing for the score. Improving the tail is the work.

## Field vs lab

| | Field (CrUX, RUM) | Lab (Lighthouse, WPT) |
|---|---|---|
| Real users | yes | no |
| Measures INP | yes | poorly |
| Attributes a cause | weakly | strongly |
| Latency to feedback | ~28-day window | seconds |

Use both, for different jobs: field data decides whether you have a problem; lab tools help
find what is causing it. Reporting a Lighthouse score as evidence that Core Web Vitals pass
is a category error.

## Sources

1. Google, *Web Vitals* — <https://web.dev/articles/vitals>
2. Google, *Largest Contentful Paint (LCP)* — <https://web.dev/articles/lcp>
3. Google, *Interaction to Next Paint (INP)* — <https://web.dev/articles/inp>
4. Google, *Cumulative Layout Shift (CLS)* — <https://web.dev/articles/cls>
5. Google, *Optimize LCP* (the four-part breakdown) —
   <https://web.dev/articles/optimize-lcp>
6. Chrome UX Report documentation — <https://developer.chrome.com/docs/crux>
7. Annie Sullivan & Milica Mihajlija, *Evolving CLS* (the windowing change) —
   <https://web.dev/articles/evolving-cls>
