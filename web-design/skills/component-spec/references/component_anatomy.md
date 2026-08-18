# Component Anatomy and API Surface

## Anatomy: name every part

Two engineers implementing "the same button" produce two different components unless the
parts are named. Anatomy is the shared vocabulary:

```
Button
├── container        (required)  — the interactive element itself
├── leading icon     (optional)
├── label            (required)  — the accessible name
├── trailing icon    (optional)  — never both a trailing icon AND a badge
└── loading indicator (state)    — replaces leading icon; container size must not change
```

For each part, record: required or optional, which token slot it uses, and what happens
when it is absent. That last one is where the bugs live — the button with no label, the
card with no image.

## Variants vs states vs sizes

Three different axes, constantly conflated:

- **Variant** — a semantic role: primary, secondary, ghost, danger. Which one to use is a
  *meaning* decision.
- **State** — a transient or contextual condition: the eight states.
- **Size** — sm/md/lg. Purely dimensional.

Keep them orthogonal. `<Button variant="primary" size="sm" disabled>` is composable;
`<Button type="primaryDisabledSmall">` is a combinatorial explosion, and it will be missing
three-quarters of the combinations.

## Keep the variant count small

Every variant is a cell in the matrix — eight states each, in two themes. Four variants of
a button in light and dark is 64 defined cells.

A good test: if the team cannot state *when* to use a variant in one sentence, it should
not exist. Most component libraries need three or four button variants; most have nine.

## API surface discipline

The props most component APIs regret:

- **A `className` escape hatch** with no constraint. Convenient, and it makes the component
  un-restylable later because arbitrary overrides are in use everywhere. If you offer it,
  offer it deliberately (a slot-based API, or a documented set of parts).
- **A `style` prop.** Bypasses the token layer entirely.
- **Boolean props that should be enums.** `isPrimary` + `isDanger` allows both to be true.
  `variant="primary" | "danger"` does not.
- **Missing `...rest` spread onto the root.** Then consumers cannot add `aria-*`,
  `data-testid`, or event handlers, and they fork the component instead.
- **Uncontrolled-only state.** Any component with internal state eventually needs to be
  controlled. Support both from the start; retrofitting is a breaking change.

## Composition beats configuration

A `<Modal title footer actions confirmLabel cancelLabel onConfirm onCancel>` API grows one
prop per request forever. A composed API —

```jsx
<Modal>
  <Modal.Title/>
  <Modal.Body/>
  <Modal.Footer/>
</Modal>
```

— absorbs new requirements without new props. The trade is that composition allows invalid
arrangements, so document the required parts.

## Responsive behaviour is part of the spec

A component that is only specified at desktop width is half-specified. Record:

- What happens below 640px — does it stack, truncate, scroll, or switch to a different
  presentation entirely (a dropdown becoming a bottom sheet)?
- What happens at 200% zoom and 320px equivalent width (WCAG 1.4.10 Reflow — no horizontal
  scrolling for content).
- What happens with a very long label, in a language 30% longer than English, and in RTL.

Container queries make most of this a component-local decision rather than a page-level
breakpoint decision — which is the right place for it, since the component does not know
the page.

## Documentation that gets read

For each component, the minimum that actually gets used:

1. **When to use it, and when to use something else.** The most-read section.
2. **The anatomy diagram** with parts named.
3. **The state matrix**, filled in.
4. **The keyboard map**, copied from the APG pattern.
5. **Two or three real examples**, using real content.
6. **Known limitations.** Honesty here prevents forks.

## Sources

1. plugin87, *ux-ui-agent-skills* (MIT) — 42 component specs with anatomy, variants, and
   the state contract. <https://github.com/plugin87/ux-ui-agent-skills>
2. Brad Frost, *Atomic Design* — <https://atomicdesign.bradfrost.com/>
3. Nathan Curtis, *Component QA in Design Systems* —
   <https://medium.com/eightshapes-llc/component-qa-in-design-systems-b18cb4decb9a>
4. Heydon Pickering, *Inclusive Components* — composition and the cost of configuration
   props. <https://inclusive-components.design/>
5. W3C, *WCAG 2.2* §1.4.10 Reflow — <https://www.w3.org/TR/WCAG22/#reflow>
6. MDN, *CSS container queries* —
   <https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries>
7. Material Design 3, component anatomy documentation —
   <https://m3.material.io/components>
