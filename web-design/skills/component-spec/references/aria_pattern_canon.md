# ARIA Pattern Canon

## The five rules of ARIA, in order of how often they are broken

1. **Use a native element if one exists.** `<button>` gives you keyboard activation, focus
   management, disabled semantics, form participation, and Windows High Contrast support
   for free. `<div role="button">` gives you a role, and a to-do list.
2. **Do not change native semantics** unless you must. `<h2 role="button">` is worse than a
   button inside a heading.
3. **All interactive ARIA controls must be keyboard operable.** A role is a promise about
   behaviour; you are now responsible for delivering it.
4. **Never put `aria-hidden="true"` on a focusable element.** Keyboard users reach
   something screen readers cannot see.
5. **All interactive elements need an accessible name.** Icon-only controls are the usual
   offenders.

## Native-first, in practice

| Need | Native | What you inherit |
|---|---|---|
| Action | `<button type="button">` | Enter/Space, focus, disabled, HCM |
| Navigation | `<a href>` | Enter, focus, context menu, middle-click, HCM |
| Boolean | `<input type="checkbox">` | Space, checked state, form data |
| Choice of one | `<input type="radio">` in `<fieldset>` | arrow-key roving, grouping |
| Modal | `<dialog>` + `showModal()` | focus trap, Escape, inert background, top layer |
| Show/hide | `<details>`/`<summary>` | toggle, expanded state, find-in-page |

`<dialog>` is the biggest win of the last few years: `showModal()` gives you a focus trap,
Escape-to-close, backdrop, and inert-ing of the rest of the page — all of which are
hundreds of lines and several bugs to reimplement.

## Keyboard conventions that users already have

Users do not read your keymap; they try the one they know. Deviating from these costs more
than it saves:

- **Enter** activates buttons and links. **Space** activates buttons, toggles checkboxes,
  and scrolls the page — never links.
- **Escape** closes the topmost dismissible thing and returns focus to what opened it.
- **Arrow keys** move *within* a composite widget (radio group, tablist, menu, listbox).
  **Tab** moves *between* widgets.
- **Home/End** jump to first/last within a composite widget.
- **Tab is not for navigating within a widget.** A radio group is one tab stop; arrows move
  inside it. Making each radio a stop turns a 12-option group into 12 tabs.

## Roving tabindex vs aria-activedescendant

The two ways to manage focus inside a composite widget:

- **Roving tabindex** — exactly one child has `tabindex="0"`, the rest `-1`; arrow keys move
  both DOM focus and the `0`. Use for tabs, menus, toolbars, radio groups.
- **`aria-activedescendant`** — DOM focus stays on the container (typically a text input);
  the attribute points at the "virtually focused" child. Use for comboboxes, where the user
  must keep typing.

Choosing wrong is the classic combobox bug: moving DOM focus into the listbox breaks typing
and confuses assistive tech.

## Live regions

- `role="status"` / `aria-live="polite"` — waits for a pause. Almost always correct.
- `role="alert"` / `aria-live="assertive"` — interrupts. Reserve for errors and data loss.
- The region must exist in the DOM **before** the content is inserted. Injecting a
  populated live region announces nothing in several screen readers.
- `aria-atomic="true"` reads the whole region on change, which is usually what you want for
  a short status message.

## Focus restoration

The most-missed piece of dialog work. On close, focus must return to the element that
opened it. Without that, the user is dropped at the top of the document with no idea what
happened. Store the trigger on open; call `.focus()` on it on close.

Same applies to drawers, popovers, and anything routed — after a client-side route change,
move focus to the new page's heading, or the change is silent.

## Testing

Static analysis and axe-core together catch perhaps 30-40% of real accessibility issues.
The remainder needs:

1. **A keyboard walkthrough.** Unplug the mouse. Can you reach, operate, and escape from
   everything? Can you always see where focus is?
2. **A screen reader pass.** VoiceOver + Safari, NVDA + Firefox, or JAWS + Chrome. Twenty
   minutes finds things no linter does.
3. **200% zoom and 320px width** (WCAG 1.4.10 Reflow).
4. **Windows High Contrast Mode**, where `box-shadow` and background-image affordances
   vanish.

## Sources

1. W3C, *ARIA Authoring Practices Guide* — <https://www.w3.org/WAI/ARIA/apg/>
2. W3C, *Using ARIA* — the five rules. <https://www.w3.org/TR/using-aria/>
3. W3C, *WCAG 2.2* §2.1.1 Keyboard, §2.5.8 Target Size, §4.1.3 Status Messages —
   <https://www.w3.org/TR/WCAG22/>
4. MDN, *`<dialog>`* — <https://developer.mozilla.org/en-US/docs/Web/HTML/Element/dialog>
5. Deque, *The accessibility coverage of automated testing* —
   <https://www.deque.com/automated-accessibility-testing-coverage/>
6. Adrian Roselli, *Under-Engineered Custom Radio Buttons and Checkboxen* —
   <https://adrianroselli.com/2017/05/under-engineered-custom-radio-buttons-and-checkboxen.html>
7. Heydon Pickering, *Inclusive Components* — <https://inclusive-components.design/>
