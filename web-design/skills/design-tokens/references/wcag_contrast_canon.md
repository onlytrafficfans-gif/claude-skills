# WCAG Contrast Canon

## The maths

WCAG 2.x contrast is a ratio of relative luminances:

```
ratio = (L_lighter + 0.05) / (L_darker + 0.05)
```

Relative luminance linearises each sRGB channel, then weights them for human sensitivity:

```
c    = channel / 255
c'   = c/12.92                    if c <= 0.03928
c'   = ((c + 0.055)/1.055) ^ 2.4  otherwise
L    = 0.2126*R' + 0.7152*G' + 0.0722*B'
```

The range is 1:1 (identical) to 21:1 (black on white). The green weighting (0.7152) is why
a mid-green and a mid-red of equal "brightness" to the eye can have very different
luminance — and why eyeballing contrast fails.

`contrast_gate.py` implements exactly this. Its output for `#000` on `#fff` is 21.0:1,
which is the specification's own reference value.

## Which threshold applies

| Context | Ratio | Criterion |
|---|---|---|
| Body text (< 24px, or < 18.66px bold) | **4.5:1** | 1.4.3 Contrast (Minimum), AA |
| Large text (>= 24px, or >= 18.66px bold) | **3:1** | 1.4.3, AA |
| UI components, states, focus indicators, meaningful graphics | **3:1** | 1.4.11 Non-text Contrast, AA |
| Body text, enhanced | 7:1 | 1.4.6 Contrast (Enhanced), AAA |
| Large text, enhanced | 4.5:1 | 1.4.6, AAA |

Three things teams routinely miss:

1. **Placeholder text is text.** It needs 4.5:1. The near-universal light-grey placeholder
   usually fails.
2. **Disabled controls are exempt** from 1.4.3 — but a disabled control nobody can see is
   still a usability failure, and 2.4.11/2.4.13 (focus appearance) still constrain focus.
3. **Focus indicators are covered by 1.4.11** at 3:1 against *adjacent* colours. A pale
   blue ring on white is the single most common failure in this category.

## Test the states, not just the resting colour

A palette validated only at rest passes the audit and fails in use. Hover darkens the
background; the text stays. Selected inverts. Error swaps the border. Each is a distinct
foreground/background pair.

The pairs worth gating, in both light and dark themes:

- body text on surface, and on raised surface
- muted text on surface (the usual failure)
- link on surface, and link-hover on surface
- accent text on accent background (the other usual failure)
- focus ring on surface (`ui`, 3:1)
- border on surface (`ui`, 3:1) where the border conveys meaning
- each feedback colour (danger/warn/success) on its own background

## Contrast is not sufficient

WCAG 1.4.1 (Use of Colour) is a separate requirement: colour must never be the *only*
means of conveying information. A red border on an invalid field passes contrast and still
fails 1.4.1 — it needs an icon, text, or both. This is why `component-spec` requires every
state to carry a non-colour signal.

## A note on APCA

APCA (Advanced Perceptual Contrast Algorithm) is the candidate replacement drafted for
WCAG 3.0, and it models perception considerably better — particularly for dark themes,
where WCAG 2.x is known to be over-permissive at the light end and over-strict at the dark
end. It is **not** yet a conformance standard.

Practical position: gate on WCAG 2.2 because that is what conformance claims and
procurement contracts reference. Use APCA as an additional signal when a dark theme passes
2.x but still reads poorly.

## Sources

1. W3C, *WCAG 2.2* §1.4.3 Contrast (Minimum) —
   <https://www.w3.org/TR/WCAG22/#contrast-minimum>
2. W3C, *WCAG 2.2* §1.4.11 Non-text Contrast —
   <https://www.w3.org/TR/WCAG22/#non-text-contrast>
3. W3C, *WCAG 2.2* §1.4.1 Use of Color — <https://www.w3.org/TR/WCAG22/#use-of-color>
4. W3C, *Understanding relative luminance* —
   <https://www.w3.org/WAI/GL/wiki/Relative_luminance>
5. Myndex Research, *APCA readability criterion* — <https://git.apcacontrast.com/>
6. Sara Soueidan, *Accessible focus indicators* —
   <https://www.sarasoueidan.com/blog/focus-indicators/>
7. plugin87, *ux-ui-agent-skills* (MIT) — contrast as a CI gate over token pairs, including
   state-aware checks. <https://github.com/plugin87/ux-ui-agent-skills>
