# Typography and Texture per Anchor

Typography and texture are where anchors are won or lost. Palette is the most visible layer
but the least distinguishing — many anchors survive a palette swap. None survives the wrong
type stack.

## The three typographic decisions

### 1. Family count and contrast
- **One family** (Swiss, Industrial): the grid and the content carry the design. Any second
  family reads as indecision.
- **Two families with high contrast** (Organic, Aurora, Retro-Futuristic): a display face
  doing the expressive work, a body face doing the reading work. The contrast must be
  *large* — a humanist serif against a geometric sans, not two similar sans faces.
- **Three or more, deliberately clashing** (Brutalist, Chaotic, Lo-Fi): the collision is
  the point. Half-hearted clashing reads as a mistake.

### 2. Scale
A modular scale (1.200 minor third, 1.250 major third, 1.333 perfect fourth) keeps sizes
related. Anchors differ in how far they push it:

| Anchor | Ratio | Display size |
|---|---|---|
| Swiss | 1.200 | restrained — 2.5-3rem max |
| Industrial | 1.200 | restrained; density beats size |
| Organic | 1.250 | moderate |
| Brutalist | 1.414 | extreme |
| Aurora | 1.500+ | extreme; display type is the hero |
| Chaotic | mixed by design | unpredictable |

### 3. Measure
Line length is the most under-set typographic value on the web. 45-75 characters is the
long-standing readable range; the anchors set `--measure` between 56ch and 80ch, with
Industrial highest (monospace at small sizes tolerates more) and Chaotic lowest.

Body line-height tracks measure: longer measure needs more leading. 1.5 is a floor for body
text — and WCAG 1.4.12 requires that user-set line-height of 1.5 not break the layout.

## Texture: the layer most designs skip

Texture is what separates a committed anchor from a coloured wireframe. Each anchor
specifies one, and the specification is deliberately narrow:

| Anchor | Texture | Implementation |
|---|---|---|
| Swiss | none | flat fields, hairline rules — the absence is the texture |
| Industrial | none | 1px borders only; no gradient, no glow |
| Brutalist | hard offset shadow | `box-shadow: 6px 6px 0 #000` — zero blur |
| Aurora | mesh gradient + grain | layered radial gradients, grain 3-6% opacity |
| Chaotic | patterns, stickers | repeating-linear-gradient, rotated blocks |
| Retro-Futuristic | scanlines + glow | `repeating-linear-gradient` overlay, glow on one element |
| Organic | paper grain | subtle noise 4-8%, soft diffuse shadow |
| Lo-Fi | halftone, misregistration | dot pattern, offset duplicate in a second colour |

Two rules govern all of them:

1. **Grain and noise belong at 3-8% opacity.** Above ~10% it stops reading as texture and
   starts reading as a rendering bug.
2. **Texture is a layer, not a property.** Implement it as one overlay element or one
   pseudo-element, so it can be removed in a single edit — including under
   `prefers-reduced-transparency` and for print.

## Font loading is a design decision

The most beautiful type stack ruined by a 900ms flash of invisible text is a worse outcome
than the second-best stack that renders immediately.

- `font-display: swap` for body text; `optional` where a swap would cause a visible shift.
- Preload the one display face actually used above the fold; do not preload six weights.
- Variable fonts pay for themselves when three or more weights are used — below that,
  static subsets are usually smaller.
- Set a real fallback stack with matched metrics (`size-adjust`, `ascent-override`) so the
  swap does not shift layout — this is a direct CLS input. See `core-web-vitals`.

## Sources

1. Ellen Lupton, *Thinking with Type*, 2nd ed. (Princeton Architectural Press).
2. Robert Bringhurst, *The Elements of Typographic Style* — the measure and scale canon.
3. Josef Müller-Brockmann, *Grid Systems in Graphic Design* — scale as system.
4. W3C, *WCAG 2.2* §1.4.12 Text Spacing — <https://www.w3.org/TR/WCAG22/#text-spacing>
5. MDN, *`font-display`* —
   <https://developer.mozilla.org/en-US/docs/Web/CSS/@font-face/font-display>
6. Katie Hempenius, *Prevent layout shifting and flashes of invisible text*, web.dev —
   <https://web.dev/articles/preload-optional-fonts>
7. Ilm-Alan, *frontend-design* (MIT) — per-anchor type and texture locks.
   <https://github.com/Ilm-Alan/frontend-design>
