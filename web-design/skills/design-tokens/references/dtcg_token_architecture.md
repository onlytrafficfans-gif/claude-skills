# DTCG Token Architecture

## What DTCG is

The Design Tokens Community Group format is a W3C-community JSON specification for design
tokens. Its value is not the syntax — it is that Figma, Style Dictionary, Tokens Studio,
and most token pipelines now read and write it, so a DTCG file is portable in a way a
bespoke `theme.js` is not.

Minimum shape:

```json
{
  "color": {
    "blue": {
      "600": { "$type": "color", "$value": "#2563eb" }
    }
  }
}
```

`$value` and `$type` are the load-bearing keys. `$description` and `$extensions` are
optional; this skill uses `$extensions.tier` to declare tier explicitly.

## The three tiers, and why two is not enough

Many teams start with two tiers — raw values and component values — and it works until the
first theme. Then `button.bg`, `card.bg`, `input.bg` and `modal.bg` all need to change in
concert, and there is no name for the concept they share.

The semantic tier *is* that name:

| Tier | Example | Changes when |
|---|---|---|
| primitive | `color.blue.600 = #2563eb` | the brand palette is redrawn |
| semantic | `action.primary -> {color.blue.600}` | the meaning is remapped (e.g. primary goes green) |
| component | `button.primary.bg -> {action.primary}` | this one component diverges |

**Direction rule:** component → semantic → primitive. Never upward, never skipping.

An upward alias (`primitive.blue.600 -> {semantic.action.primary}`) inverts the dependency
graph and makes the palette depend on the UI. A tier skip
(`button.bg -> {primitive.blue.600}`) is legal but silently opts that component out of
theming — which is discovered at the worst possible moment.

`token_validator.py` errors on the first and warns on the second.

## Theming: swap semantics, freeze primitives

```
/* light */  --semantic-text-body: {primitive.gray.900};
/* dark  */  --semantic-text-body: {primitive.gray.050};
```

`primitive.gray.900` is the *same colour* in both themes. What changes is which primitive
the semantic token points at.

The anti-pattern is redefining primitives per theme — `gray.900` meaning near-black in
light and near-white in dark. The names then describe nothing, and every future reader has
to know the theme to know the value.

Multi-brand works identically: one primitive set per brand, one shared semantic layer.

## The categories worth tokenising

Colour is the obvious one; these are the ones teams regret skipping:

- **Spacing** — a scale (4/8/12/16/24/32/48/64) rather than ad-hoc px. Rhythm dies by a
  thousand `padding: 22px`.
- **Typography** — family, size ramp, line-height, weight, letter-spacing as a composite.
- **Motion** — duration and easing. Without tokens, every component invents its own timing
  and the interface feels assembled rather than designed. (See `web-motion`.)
- **Layering** — a named z-index scale. This is the only reliable cure for `z-index: 9999`.
- **Radius / border / shadow** — the three properties that most strongly express an
  aesthetic anchor, and the three most often left at framework defaults.

## Alias cycles

`a -> {b}`, `b -> {c}`, `c -> {a}` is uncommon by hand and routine after a Figma sync or a
merge. It usually surfaces as a stack overflow inside the build tool, several steps removed
from the cause. `token_validator.py` chases every alias chain and reports the cycle
explicitly.

## $type matters for multi-platform

`"16px"` means something different to a Style Dictionary iOS transform (pt), an Android
transform (dp), and CSS. Without `$type`, transforms guess. If iOS or Android are in scope,
type correctness is mandatory up front — retrofitting it across a mature token set is
tedious and error-prone.

## Sources

1. Design Tokens Community Group, *Design Tokens Format Module* —
   <https://tr.designtokens.org/format/>
2. plugin87, *ux-ui-agent-skills* (MIT) — the three-tier architecture and 14 token
   categories. <https://github.com/plugin87/ux-ui-agent-skills>
3. Nathan Curtis, *Naming Tokens in Design Systems* —
   <https://medium.com/eightshapes-llc/naming-tokens-in-design-systems-9e86c7444676>
4. Amazon, *Style Dictionary* documentation — the transform model that makes `$type`
   load-bearing. <https://styledictionary.com/>
5. Brad Frost, *Atomic Design* — the hierarchy the tiers mirror.
   <https://atomicdesign.bradfrost.com/>
6. Material Design 3, *Design tokens* — a large production example of the
   primitive/semantic split. <https://m3.material.io/foundations/design-tokens/>
7. Adobe Spectrum, *Design tokens* — theming across platforms.
   <https://spectrum.adobe.com/page/design-tokens/>
