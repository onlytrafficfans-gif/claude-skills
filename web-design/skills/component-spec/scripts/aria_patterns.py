#!/usr/bin/env python3
"""WAI-ARIA Authoring Practices data for common web components.

Keyboard maps, required roles/attributes, focus behaviour, and the pitfall that most
often breaks each pattern in practice. Source: W3C WAI-ARIA Authoring Practices Guide.

Stdlib only; data module imported by the sibling tools.
"""
from __future__ import annotations

PATTERNS: dict[str, dict] = {
    "button": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/button/",
        "native": "<button>",
        "roles": ["button"],
        "attributes": ["aria-pressed (toggle buttons only)", "aria-disabled (if not using [disabled])"],
        "keyboard": {"Enter": "activate", "Space": "activate"},
        "focus": "Must be in the tab order. Never remove the focus ring without replacing it.",
        "pitfall": "A <div onClick> is not a button: no keyboard activation, no role, no disabled semantics. Use <button type='button'>.",
    },
    "link": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/link/",
        "native": "<a href>",
        "roles": ["link"],
        "attributes": ["href (required — without it, it is not a link)"],
        "keyboard": {"Enter": "activate"},
        "focus": "In tab order via href. Space must NOT activate a link (that is button behaviour).",
        "pitfall": "Repeated 'Learn more' text. WCAG 2.4.4 — link purpose must be clear from the link, or its context.",
    },
    "checkbox": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/checkbox/",
        "native": "<input type=checkbox>",
        "roles": ["checkbox"],
        "attributes": ["aria-checked (true|false|mixed)", "aria-describedby for error text"],
        "keyboard": {"Space": "toggle"},
        "focus": "Focus the input itself, not the wrapping label.",
        "pitfall": "Indeterminate state must be aria-checked='mixed', and the visual must show a dash, not an empty box.",
    },
    "switch": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/switch/",
        "native": "<input type=checkbox role=switch>",
        "roles": ["switch"],
        "attributes": ["aria-checked (true|false — never mixed)"],
        "keyboard": {"Space": "toggle", "Enter": "toggle (optional)"},
        "focus": "Standard tab order.",
        "pitfall": "A switch takes effect immediately. If it needs a Save button, it should be a checkbox.",
    },
    "radio": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/radio/",
        "native": "<input type=radio> in a <fieldset>",
        "roles": ["radiogroup", "radio"],
        "attributes": ["aria-checked", "group needs an accessible name via <legend> or aria-label"],
        "keyboard": {"Arrow keys": "move and select within group", "Tab": "enter/leave the group (one stop total)"},
        "focus": "Roving tabindex: the group is ONE tab stop, arrows move within it.",
        "pitfall": "Making every radio a tab stop. A 12-option group then costs 12 tabs to pass.",
    },
    "tabs": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/tabs/",
        "native": "none",
        "roles": ["tablist", "tab", "tabpanel"],
        "attributes": ["aria-selected", "aria-controls", "aria-labelledby on the panel"],
        "keyboard": {"Arrow Left/Right": "move between tabs", "Home/End": "first/last tab",
                     "Tab": "move from tablist into the active panel"},
        "focus": "Roving tabindex across tabs; the panel is focusable if it has no focusable children.",
        "pitfall": "Tabs that are links causing navigation. Also: forgetting the panel needs aria-labelledby pointing at its tab.",
    },
    "accordion": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/accordion/",
        "native": "<details>/<summary>",
        "roles": ["button (on the header)", "region (on the panel)"],
        "attributes": ["aria-expanded", "aria-controls"],
        "keyboard": {"Enter": "toggle", "Space": "toggle"},
        "focus": "Headers are in the tab order; panels are not, unless focusable content exists.",
        "pitfall": "Animating height without also toggling visibility/hidden — collapsed content stays reachable by screen readers and Tab.",
    },
    "modal": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/",
        "native": "<dialog> with showModal()",
        "roles": ["dialog"],
        "attributes": ["aria-modal='true'", "aria-labelledby (the title)", "aria-describedby (optional)"],
        "keyboard": {"Escape": "close", "Tab/Shift+Tab": "cycle within the dialog only"},
        "focus": "Trap focus inside. Move focus to the dialog on open; RESTORE it to the trigger on close.",
        "pitfall": "Not restoring focus on close. The user is dumped at the top of the document with no context.",
    },
    "tooltip": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/tooltip/",
        "native": "none",
        "roles": ["tooltip"],
        "attributes": ["aria-describedby on the trigger"],
        "keyboard": {"Escape": "dismiss", "Focus": "show on keyboard focus, not only on hover"},
        "focus": "The tooltip itself is never focusable. The trigger must be.",
        "pitfall": "Hover-only tooltips. WCAG 1.4.13 requires content to be hoverable, dismissible, and persistent.",
    },
    "combobox": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/combobox/",
        "native": "none (<datalist> is limited)",
        "roles": ["combobox", "listbox", "option"],
        "attributes": ["aria-expanded", "aria-controls", "aria-activedescendant", "aria-autocomplete"],
        "keyboard": {"Arrow Down": "open / move to next option", "Arrow Up": "previous option",
                     "Enter": "select", "Escape": "close and revert", "Home/End": "first/last option"},
        "focus": "Focus stays in the text input; aria-activedescendant tracks the highlighted option.",
        "pitfall": "Moving DOM focus into the listbox. It breaks typing and confuses screen readers — use aria-activedescendant.",
    },
    "menu": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/menu-button/",
        "native": "none",
        "roles": ["button", "menu", "menuitem"],
        "attributes": ["aria-haspopup='menu'", "aria-expanded"],
        "keyboard": {"Enter/Space/Arrow Down": "open and focus first item", "Arrow Up/Down": "move",
                     "Escape": "close and return focus to the button", "Home/End": "first/last"},
        "focus": "Focus moves into the menu; returns to the button on close.",
        "pitfall": "Using role='menu' for site navigation. That role means an application menu — plain nav should be <nav> with a list.",
    },
    "table": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/table/",
        "native": "<table>",
        "roles": ["table", "row", "columnheader", "rowheader", "cell"],
        "attributes": ["scope on <th>", "aria-sort on sortable headers", "<caption> for the accessible name"],
        "keyboard": {"Tab": "to interactive cell content only (a static table is not a widget)"},
        "focus": "A static table has no focus management. A grid (role='grid') does — do not mix them up.",
        "pitfall": "Divs with display:table. Screen readers lose row/column relationships entirely.",
    },
    "toast": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/alert/",
        "native": "none",
        "roles": ["status (polite)", "alert (assertive)"],
        "attributes": ["aria-live", "aria-atomic='true'"],
        "keyboard": {"Escape": "dismiss when focusable actions exist"},
        "focus": "Do NOT steal focus for a passive toast. If it contains an action, it must be reachable.",
        "pitfall": "Auto-dismiss timers shorter than the time to read them — WCAG 2.2.1 requires the timing be adjustable.",
    },
    "drawer": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/",
        "native": "<dialog>",
        "roles": ["dialog"],
        "attributes": ["aria-modal (only if it blocks the page)", "aria-labelledby"],
        "keyboard": {"Escape": "close", "Tab": "trapped when modal, free when not"},
        "focus": "Modal drawer: trap and restore. Non-modal: no trap, but restore focus on close.",
        "pitfall": "Trapping focus in a non-modal drawer, so the rest of the page is unreachable for keyboard users.",
    },
    "pagination": {
        "apg": "https://www.w3.org/WAI/ARIA/apg/patterns/link/",
        "native": "<nav> + list of <a>",
        "roles": ["navigation"],
        "attributes": ["aria-label='Pagination'", "aria-current='page' on the active page"],
        "keyboard": {"Tab": "through page links", "Enter": "activate"},
        "focus": "After navigating, move focus to the results heading so screen-reader users know it changed.",
        "pitfall": "Omitting aria-current, so there is no non-visual way to know which page you are on.",
    },
}

ALIASES = {
    "dialog": "modal", "select": "combobox", "autocomplete": "combobox", "typeahead": "combobox",
    "dropdown": "menu", "menu-button": "menu", "toggle": "switch", "snackbar": "toast",
    "notification": "toast", "sidebar": "drawer", "sheet": "drawer", "datagrid": "table",
    "data-table": "table", "disclosure": "accordion", "collapse": "accordion", "btn": "button",
}


def resolve(name: str) -> str | None:
    key = name.strip().lower().replace("_", "-")
    return key if key in PATTERNS else ALIASES.get(key)
