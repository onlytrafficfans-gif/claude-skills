# Performance Budget Method

## The translation problem

"LCP under 2.5 seconds" is the right target and the wrong instruction. A developer choosing
between two chart libraries cannot evaluate it. "The JS budget is 90KB and we are at 84KB"
is a decision they can make in ten seconds.

A budget must be stated in the currency of the decisions people actually make.

## Deriving KB from seconds

`weight_budget.py` runs this model:

```
transfer_window = LCP_target - TTFB - render_overhead
total_bytes     = transfer_window × effective_throughput
```

Then it allocates that total across asset classes:

| Class | Share |
|---|---|
| HTML | 5% |
| CSS | 10% |
| JS | 30% |
| Images | 40% |
| Fonts | 10% |
| Other | 5% |

With one adjustment: **the JS allowance is divided by 3**, because a kilobyte of JavaScript
costs parse, compile, and execute time on top of transfer. On a mid-range Android CPU that
is roughly triple the cost of a kilobyte of image data, which merely decodes. Treating them
as equivalent is why "we only added 200KB" turns into a second of INP.

Worked example, `slow-4g` (200KB/s, TTFB 0.7s), LCP target 2.5s:

```
transfer window = 2.5 - 0.7 - 0.5 = 1.3s
total           = 1.3 × 200 = 260KB
  js            = 260 × 0.30 / 3 ≈ 26KB
  images        = 260 × 0.40    ≈ 104KB
```

26KB of JavaScript is a shock the first time you see it. That is the point — it is roughly
what the number has to be for a 2.5s LCP on a real mobile connection, and it explains why
so many sites fail.

## Choosing the profile

Plan against **slow-4g** unless you have field data saying otherwise. Not because it is
pessimistic, but because:

- Networks are variable. A "fast" connection is fast on average and slow in the tail — and
  the tail is what p75 measures.
- Device CPU matters more than bandwidth for JS-heavy pages, and mid-range Android is where
  the median user is.
- Planning against cable produces sites that are fast only for the people who built them.

If `weight_budget.py` reports `INFEASIBLE`, TTFB alone has consumed the target. That is a
backend or infrastructure finding — edge caching, a faster origin, fewer redirects — and no
amount of front-end work will get under it.

## Enforcement

A budget that is not enforced degrades by 5KB at a time, invisibly, and each individual
increase is defensible.

Options, roughly in order of effectiveness:

1. **CI fails the build on regression.** `bundlesize`, `size-limit`, or
   `weight_budget.py --actual-js $(...)` against your build output.
2. **Lighthouse CI with assertions** on the metrics themselves.
3. **A RUM dashboard with alerts on p75.** Catches what synthetic misses.
4. **A dashboard nobody is paged for.** Better than nothing, marginally.

Set the initial budget at today's measured value, not at the ideal. A budget that fails on
day one gets disabled on day two. Ratchet it down as wins land.

## Third parties

Third-party scripts are usually the largest single cost and the least examined, because
nobody on the engineering team chose them. Give them their own budget line, and:

- Load them with `async`/`defer`, never synchronously.
- Facade heavy embeds — a static thumbnail that loads the real YouTube/Maps/chat widget on
  click.
- Measure each one's INP contribution before renewing it.
- Ask what happens if it fails to load. If the answer is "the page breaks", that is a
  reliability problem too.

## What to report

Four numbers, monthly:

1. p75 LCP, INP, CLS from the field.
2. Total transferred bytes at p75.
3. Budget headroom or overage per asset class.
4. The largest single regression since last month, with its owner.

That last one is the only line that reliably changes behaviour.

## Sources

1. Tim Kadlec, *Performance Budgets* — <https://timkadlec.com/2013/01/setting-a-performance-budget/>
2. Alex Russell, *The Performance Inequality Gap* —
   <https://infrequently.org/2022/12/performance-baseline-2023/>
3. Addy Osmani, *The Cost of JavaScript* — parse/compile/execute as the real cost.
   <https://medium.com/dev-channel/the-cost-of-javascript-in-2018-7d8950fbb5d4>
4. Google, *Performance budgets 101* — <https://web.dev/articles/performance-budgets-101>
5. Google, *Third-party JavaScript performance* —
   <https://web.dev/articles/third-party-javascript>
6. Steve Souders, *High Performance Web Sites* (O'Reilly) — the original budget argument.
7. Google, *Lighthouse CI* — <https://github.com/GoogleChrome/lighthouse-ci>
