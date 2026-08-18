# The Eight-State Contract

A component is specified when every variant has a defined appearance and behaviour in all
eight states. Anything less is discovered during implementation, which is exactly why the
invisible states are the ones that break.

---

## default
The resting state. Everything else is defined relative to it, so specify it first and fully:
background, foreground, border, radius, shadow, padding, typography.

---

## hover
**Failure mode:** treated as the primary affordance.

Hover does not exist on touch, and it does not exist for keyboard users. If hover is the
only way to discover that something is interactive, it is undiscoverable for most of your
traffic. Hover *reinforces* an affordance; it never carries it.

Also: hover on a touch device produces the "sticky hover" bug, where the state latches
after a tap. Guard with `@media (hover: hover)`.

---

## focus
**Failure mode:** removed for looking untidy.

`outline: none` with no replacement is the single most common accessibility defect on the
web. It makes an interface unusable by keyboard while leaving it visually identical, so it
survives every review that does not include a keyboard.

Rules:
- Use `:focus-visible`, not `:focus`. The browser then applies the ring for keyboard
  interaction and omits it for mouse clicks — the actual thing designers want when they
  reach for `outline: none`.
- The indicator needs **3:1 contrast against adjacent colours** (WCAG 1.4.11), and WCAG 2.2
  adds 2.4.11 Focus Not Obscured and 2.4.13 Focus Appearance.
- `outline-offset` gives a ring room to breathe without changing layout. `box-shadow` rings
  disappear in Windows High Contrast Mode; `outline` does not.

---

## active
**Failure mode:** omitted because it lasts 100ms.

Its absence is felt rather than seen: the control feels dead on press. A small depress,
scale, or darkening is enough. Keep it under ~100ms — this is the one state where instant
is correct.

---

## disabled
**Failure mode:** designed, never specified; and implemented with `[disabled]` when it
should not be.

`[disabled]` removes the element from the tab order and from the accessibility tree, so a
screen-reader user cannot discover that the control exists or why it is unavailable.

- Use `[disabled]` when the control is genuinely irrelevant right now.
- Use `aria-disabled="true"` plus an intercepted handler when the user should be able to
  find it and learn why — a submit button blocked by validation, for example.

Either way, disabled needs *three* signals: reduced contrast, a `cursor: not-allowed`, and
removal of the hover state. And say *why* it is disabled, near it.

Note: WCAG exempts disabled controls from contrast minimums. That is a conformance
statement, not a usability one — a control nobody can see is still a problem.

---

## loading
**Failure mode:** a spinner and nothing else.

A spinner is a purely visual event. To a screen reader, the page simply went quiet.

- `aria-busy="true"` on the region being updated, removed when done.
- Announce completion through a live region (`role="status"` for polite).
- Prefer a skeleton matching the incoming layout over a centred spinner: it reserves the
  space, which prevents the layout shift that CLS measures.
- Keep the control's dimensions stable. A button that shrinks when its label becomes a
  spinner moves everything after it.

---

## selected
**Failure mode:** conflated with focus or active.

Three genuinely different concepts:
- **focus** — where keyboard input is going *right now*
- **active** — being pressed *right now*
- **selected** — a persistent choice among peers

All three can be true at once, and a user must be able to tell them apart. Selected needs a
persistent, non-colour marker: a check, a filled background with a border change, an
underline. Semantics: `aria-selected` inside a listbox/tablist, `aria-current` for
navigation and pagination, `aria-checked` for checkbox/radio/switch.

---

## error
**Failure mode:** a red border.

Red alone fails WCAG 1.4.1 and is invisible to a meaningful fraction of users. An error
state needs all of:

- an **icon** or shape change,
- **message text** that says what is wrong *and* how to fix it (WCAG 3.3.3 Error
  Suggestion),
- `aria-invalid="true"` on the field,
- `aria-describedby` pointing at the message so it is announced with the field,
- and focus management: move focus to the first invalid field on submit.

The message belongs next to the field, not only in a summary at the top. Both is better.

---

## The matrix

Eight states × N variants. A three-variant button is 24 cells. That number is the argument
for the spec: nobody holds 24 cells in their head, so any cell not written down is a cell
being improvised in code.

## Sources

1. plugin87, *ux-ui-agent-skills* (MIT) — the eight-state contract.
   <https://github.com/plugin87/ux-ui-agent-skills>
2. W3C, *WCAG 2.2* §1.4.1 Use of Color, §1.4.11 Non-text Contrast, §2.4.7 Focus Visible,
   §2.4.11 Focus Not Obscured, §2.4.13 Focus Appearance, §3.3.3 Error Suggestion —
   <https://www.w3.org/TR/WCAG22/>
3. Sara Soueidan, *A guide to designing accessible, WCAG-conformant focus indicators* —
   <https://www.sarasoueidan.com/blog/focus-indicators/>
4. Adrian Roselli, *Disabled Buttons Suck* —
   <https://adrianroselli.com/2024/02/dont-disable-form-controls.html>
5. Nielsen Norman Group, *Indicators, Validations, and Notifications* —
   <https://www.nngroup.com/articles/indicators-validations-notifications/>
6. MDN, *`:focus-visible`* —
   <https://developer.mozilla.org/en-US/docs/Web/CSS/:focus-visible>
7. W3C, *ARIA Authoring Practices Guide* — state semantics per pattern.
   <https://www.w3.org/WAI/ARIA/apg/>
