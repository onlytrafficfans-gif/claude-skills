# Anti-Slop Doctrine

Nine patterns that mark a page as machine-default, why each one appears, and what to do
instead. These are the rules `slop_linter.py` enforces.

## The underlying claim

None of these patterns is a bug. Each is a **place where a default was accepted instead of
a decision being made**. A page accumulates them not through incompetence but through
absence of constraint — and their co-occurrence is what makes thousands of unrelated sites
look identical.

The doctrine is therefore not "avoid these nine strings". It is: *every visible element
should be traceable to a decision someone made.*

---

## HIGH severity

### 1. Placeholder content
`lorem ipsum`, `John Doe`, `jane@example.com`, `Acme Inc`.

Fabricated data posing as real is the single most recognisable tell. It also causes
concrete damage: a layout tuned to a 4-word headline breaks on the real 14-word one, and a
table designed for 3 rows breaks at 300.

**Instead:** get the real strings before layout is fixed. If they do not exist, ask —
inventing them silently transfers a design decision to a guess.

### 2. The default gradient hero
`linear-gradient(#6366f1 → #a855f7)`, `from-purple-600 to-pink-500`.

Indigo-500 through purple-500 is the default accent of the two most-used CSS frameworks, so
it is what appears when nobody chooses. It reads as "generated" faster than any other
single element.

**Instead:** if Aurora is genuinely the anchor, make the typography the subject and demote
the gradient to a background layer. Otherwise pick another anchor.

### 3. Machine-register copy
"Elevate your workflow", "Unlock the power of", "Seamlessly integrate", "in today's
fast-paced world", "supercharge", "revolutionize".

This register optimises for sounding like marketing rather than for saying anything. It is
also load-bearing for the generic look: the copy and the layout reinforce each other.

**Instead:** write from product truth. What does it do, for whom, and what happens next.

---

## MED severity

### 4. Emoji as icons
`<h1>✨ Feature</h1>`, `🚀` in a button.

Emoji render differently on every platform, carry no useful semantics for screen readers
(they announce as their CLDR name, mid-sentence), and mark the page as unconsidered.

**Instead:** a real icon set with `aria-hidden="true"` and a text label, or no icon.

### 5. Default palette hardcodes
`bg-gray-100`, `text-blue-600`, `border-slate-200`.

Using the framework's shipped ramp directly means the palette is the framework's decision,
not the brand's. It also makes theming and dark mode a find-and-replace exercise.

**Instead:** a semantic token layer. This finding is the signal to route to `design-tokens`.

### 6. The mono-caps eyebrow
`uppercase tracking-widest text-xs` above every heading.

Filler structure: it occupies the slot where real content should be, and appears because
the layout expected three lines and only two existed.

**Instead:** cut it, or replace it with something a reader needs.

---

## LOW severity

### 7. Generic CTAs
"Get Started", "Learn More", "Click here".

They describe the mechanism, not the outcome. "Learn more" is also a well-documented
screen-reader problem when repeated: a link list of nine identical "Learn more" entries
carries no information out of context.

**Instead:** name the next step — "Start a 14-day trial", "Read the API reference".

### 8. Default card chrome
`rounded-2xl shadow-lg`.

Six of the eight anchors forbid this combination outright. Its ubiquity is exactly what
makes it invisible as a choice.

**Instead:** take `--radius` and `--shadow` from the committed anchor.

### 9. Unsubstantiated social proof
"Trusted by thousands of teams", "Loved by 10k+ developers", grey placeholder logo rows.

An unnamed number is not proof, and readers have learned to discount it.

**Instead:** name the customers, or cut the section.

---

## Using the linter honestly

`slop_linter.py` is a **pattern matcher, not a judge.** Two consequences:

- **False positives exist.** `text-gray-600` inside a vendored third-party component is not
  your design decision. Scope the scan; do not contort code to satisfy a regex.
- **Passing is not sufficient.** A page with zero findings can still be entirely
  characterless. The linter catches accepted defaults; it cannot detect the *absence* of a
  differentiator. That check is human, and it is question 3 in the forcing-question library.

## Sources

1. Ilm-Alan, *frontend-design* (MIT) — the content-discipline rules this doctrine extends.
   <https://github.com/Ilm-Alan/frontend-design>
2. plugin87, *ux-ui-agent-skills* (MIT) — the "anti-slop doctrine" framing and taste-audit
   heuristics. <https://github.com/plugin87/ux-ui-agent-skills>
3. Nielsen Norman Group, *"Learn More" Links: You Can Do Better* —
   <https://www.nngroup.com/articles/learn-more-links/>
4. Karen McGrane, *Content Strategy for Mobile* (A Book Apart) — on designing around real
   content rather than placeholders.
5. W3C, *WCAG 2.2* §2.4.4 Link Purpose (In Context) — the accessibility case against
   repeated generic link text. <https://www.w3.org/TR/WCAG22/#link-purpose-in-context>
6. Unicode CLDR, emoji annotation data — what a screen reader actually announces.
   <https://cldr.unicode.org/>
7. Google, *Web Almanac* — measured convergence of web pages on framework defaults.
   <https://almanac.httparchive.org/>
