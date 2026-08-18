# Design Brief Canon — why thin briefs produce generic websites

## The core claim

The quality ceiling of a web design is set by the brief, not by the executor. An agent
given "make it look modern and clean" will produce the statistical centre of its training
distribution — which in 2026 means a centered hero, a gradient, three feature cards, and
a testimonial row. That is not a taste failure. It is an information failure: nothing in
the brief excluded that output.

Specificity is therefore upstream of taste, and the cheapest lever available.

## The six dimensions

`brief_readiness.py` scores these. Weights reflect how much each one narrows the space.

### 1. Audience (weight 2)
One concrete person, not a segment. "Backend engineers evaluating us against Datadog"
excludes far more designs than "developers". Register, information density, proof type,
and even scroll length all follow from the reader.

### 2. Product truth (weight 2)
The real strings, numbers, code samples, and edge cases the design must carry. Layouts
designed around placeholder content break the moment real content arrives — a headline
that was 4 words is 14, a table that had 3 rows has 300. Fabricated demo data is also the
single most recognisable marker of machine-generated design work.

### 3. Anti-reference (weight 2)
What it must *not* look like. This is the highest-yield question in the entire intake.
A positive reference ("like Stripe") is interpreted loosely and drifts toward the mean.
A negative one ("not another purple-gradient SaaS template") is a hard constraint that
survives every downstream decision.

### 4. Positive reference (weight 1)
Useful, but only when paired with *which part*. "Like Linear" is noise; "the typographic
restraint of Linear, not its colour" is a directive.

### 5. Constraints (weight 1)
Brand assets, framework, existing design system, accessibility target, locale and
direction (LTR/RTL), device mix. Constraints are generative — they remove options, which
is what makes a result specific.

### 6. Success (weight 1)
One measurable outcome. It settles arguments that adjectives cannot.

## The refusal

Below threshold, the correct behaviour is to ask, not to proceed. Asking one high-weight
question costs a turn. Proceeding costs a full design cycle, and the rebuild is usually
worse than the original because the second attempt inherits the first one's structure.

Ask **one** question per turn, highest weight first, with a recommended answer attached.
A six-field intake form gets abandoned; a single question with a suggested answer gets
answered.

## Sources

1. Ilm-Alan, *frontend-design* skill (MIT) — anchor commitment and content discipline;
   the "nothing left to default" rule. <https://github.com/Ilm-Alan/frontend-design>
2. Nielsen Norman Group, *Personas Make Users Memorable for Product Team Members*.
   <https://www.nngroup.com/articles/persona/>
3. Erika Hall, *Just Enough Research* (Rosenfeld Media, 2nd ed.) — on how research
   questions constrain design space rather than decorate it.
4. Matt Pocock, *grill-me* discipline — one forcing question at a time, each with a
   recommended answer. <https://github.com/mattpocock>
5. Jared Spool, *The Dip in the Design Process* — on the cost asymmetry between asking
   early and rebuilding late. <https://articles.uie.com/>
6. Nathan Curtis, *Design Systems: Governance* — on constraints as generative inputs.
   <https://medium.com/eightshapes-llc>
7. Google, *Web Almanac* — on the measurable convergence of web design toward template
   defaults. <https://almanac.httparchive.org/>
