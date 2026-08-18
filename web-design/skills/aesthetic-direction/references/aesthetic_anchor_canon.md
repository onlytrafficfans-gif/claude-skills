# Aesthetic Anchor Canon

Eight anchors, each with a lineage, a token block, a differentiator, and a failure mode.
Derived from [Ilm-Alan/frontend-design](https://github.com/Ilm-Alan/frontend-design) (MIT)
and expanded with historical grounding and explicit failure modes.

## Why anchors instead of adjectives

"Modern", "clean", "premium" and "bold" do not constrain anything — every anchor below can
be argued to satisfy all four. An anchor constrains because it fixes values: a radius, a
border width, a shadow, a type stack. You can check fidelity against it. You cannot check
fidelity against "clean".

The corollary: **anchors do not blend.** Swiss forbids the shadow that Brutalist requires.
Industrial forbids the glow that Retro-Futuristic depends on. A 70/30 mix does not read as
sophisticated fusion; it reads as neither, which is to say, as a default.

---

## 1. Swiss

**Lineage.** International Typographic Style, Basel and Zürich, 1950s. Müller-Brockmann,
Ruder, Hofmann. Grid as an ethical position: objective, legible, designer-invisible.

**Locks.** `--radius: 0`, `--shadow: none`, `--border-width: 1px`, one accent, one type
family across display and body, 12-column grid with a hard baseline.

**Differentiator.** Expose the grid. A visible rule line or a hanging indent is structure
made legible, not decoration.

**Failure mode.** A radius or a shadow. Either one converts Swiss into generic corporate
instantly, because those are the two defaults Swiss exists to refuse.

**Best for.** Documentation, editorial, B2B where credibility outranks warmth.

---

## 2. Industrial

**Lineage.** Terminal interfaces, Bloomberg terminals, aviation and industrial control
panels. Monospace as an honesty signal: nothing is being smoothed over.

**Locks.** Near-black surface, monospace for display *and* body, one semantic accent,
flat 1px borders, tabular numerals, no shadow.

**Differentiator.** Data is the ornament. A dense, correctly aligned table of real numbers
is the aesthetic statement.

**Failure mode.** Adding a glow to the accent. Glow belongs to Retro-Futuristic; in
Industrial it reads as a costume.

**Best for.** Developer tools, observability, dashboards, infrastructure.

---

## 3. Brutalist

**Lineage.** Web brutalism, c. 2014-2020 — a reaction against flat-design homogeneity,
itself borrowing the name from béton brut architecture. Raw structure, visible seams.

**Locks.** `--radius: 0`, `--border-width: 3px`, hard offset shadow (`6px 6px 0`, no
blur), primary colours at full saturation, deliberately mismatched system fonts.

**Differentiator.** Collision. Let a block overlap the viewport edge or another element.

**Failure mode.** Softening. Adding blur to the offset shadow is the exact move that
turns Brutalist back into the default card.

**Best for.** Portfolios, launches, brands that gain from being unignorable.
**Avoid for.** Finance, healthcare, enterprise procurement — anywhere calm is the product.

---

## 4. Aurora Maximalism

**Lineage.** Post-2022 AI-product marketing sites; mesh gradients, variable fonts at
display sizes, dark canvases.

**Locks.** Very dark violet-black surface, mesh gradient, oversized variable display type,
`--radius: 20px`, long soft coloured shadow, film grain at 3-6%.

**Differentiator.** One enormous piece of variable-weight type carrying the entire hero,
with no card grid beneath it.

**Failure mode.** This anchor is closest to the default. The purple-gradient-plus-three-cards
page *is* degenerate Aurora. The discipline: make the **typography** the subject and demote
the gradient to background. If you cannot, pick a different anchor.

**Best for.** AI products, category creation, launches.

---

## 5. Chaotic Maximalism

**Lineage.** Zine culture, David Carson's *Ray Gun*, Y2K web, contemporary fashion
microsites. Legibility deliberately traded for energy.

**Locks.** Clashing pastel + neon pairs, three or more typefaces, asymmetric radii,
patterned surfaces, collaged overlapping layout.

**Differentiator.** Let a pattern run beneath text and solve legibility with a solid
backing block rather than by toning the pattern down.

**Failure mode.** Half-commitment. Two pastels and one rotated card is not chaotic, it is
untidy — the worst outcome available.

**Best for.** Music, fashion, events, youth brands.
**Cost.** Comprehension. Do not use it where a user must complete a task.

---

## 6. Retro-Futuristic

**Lineage.** Synthwave, vaporwave, cyberpunk, arcade cabinets, CRT phosphor.

**Locks.** True black, period display faces (Orbitron, VT323), paired neon accents
(magenta + cyan), scanlines, glow used sparingly.

**Differentiator.** A scanline or chromatic-aberration layer over **one** element.

**Failure mode.** Glow on everything. Glow is punctuation.

**Accessibility note.** Neon on black frequently fails WCAG 1.4.3 at body sizes. Run the
contrast gate in `design-tokens` before committing.

---

## 7. Organic

**Lineage.** Craft and slow-brand identity design; humanist typography, natural dye
palettes, letterpress and paper stock references.

**Locks.** Warm off-white paper surface, earth palette, humanist serif for display and
body, `--radius: 24px`, soft diffuse shadow, paper grain at 4-8%.

**Differentiator.** One large uncropped photographic or illustrated element with genuine
texture — not a stock hero.

**Failure mode.** Drifting into "friendly SaaS": rounded blue cards on pure white. The
earth palette is what holds the anchor.

---

## 8. Lo-Fi

**Lineage.** Photocopied zines, Risograph printing, punk flyers, early personal web.

**Locks.** Paper-yellow surface, mixed system fonts (Courier + Verdana), elements rotated
2-8°, halftone dots, off-register second colour, `--radius: 0`.

**Differentiator.** Print artefacts — a visible halftone dot, misregistration, a photocopy
edge.

**Failure mode.** Clean alignment. If nothing is off-register it is just a beige website.

---

## Sources

1. Ilm-Alan, *frontend-design* skill (MIT) — the eight anchors and the fidelity rule.
   <https://github.com/Ilm-Alan/frontend-design>
2. Josef Müller-Brockmann, *Grid Systems in Graphic Design* (Niggli) — the Swiss lineage.
3. Ellen Lupton, *Thinking with Type*, 2nd ed. (Princeton Architectural Press) — type as
   structural decision rather than decoration.
4. David Carson & Lewis Blackwell, *The End of Print* — the chaotic-maximalist lineage.
5. Pascal Deville, *Brutalist Websites* — the web-brutalism archive and its rationale.
   <https://brutalistwebsites.com/>
6. W3C, *WCAG 2.2* §1.4.3 Contrast (Minimum) — the constraint every dark/neon anchor must
   survive. <https://www.w3.org/TR/WCAG22/#contrast-minimum>
7. Michael Bierut, *How to Use Graphic Design to Sell Things…* (Thames & Hudson) — on the
   single memorable move.
