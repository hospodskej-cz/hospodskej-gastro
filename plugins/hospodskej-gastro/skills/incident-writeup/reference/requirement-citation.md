# Citing the rule

**An incident is always against a specific rule of the venue, never just
"it wasn't right".** An incident without a cited rule cannot be approved, and
`root-cause` drafts no corrective action against it. This is the field the
whole chain waits on, so it is worth being strict about.

## What counts as a rule

A rule is **stated, checkable and locatable in a document the venue keeps**.
Where it usually lives:

| Source | Typical content | Locator needed |
|---|---|---|
| HACCP plan (systém kritických bodů) | Critical points, limits, what to do on a deviation | Page and the critical point: *"s. 7, KB 1 Příjem zboží"* |
| SOP or kitchen instruction | Receiving, cooling, reheating, labelling, allergen handling | Section or heading |
| Sanitační řád / cleaning plan | What is cleaned, how often, with what | Area and line |
| Allergen procedure | How allergen requests are taken and kept apart | Section |
| Wiki article in Hospodskej | Any of the above kept as an article (`search_wiki`, `get_wiki_article`) | Article title and id, the paragraph |
| Supplier terms or order spec | Delivery temperature, packaging, dates, complaint window | Clause or line |
| DDD contract and protocol | Pest-control visits and findings | Protocol date and item |
| A regulation | Only when the document was read in this session | Article, annex, chapter |

Each citation gives four things: **the document, the place in it, the
requirement in its own words, and the version in force on the day.** A
citation without a place ("je to někde v HACCP") sends the next person back
to do the work again.

## The number is the venue's

The temperature for a delivery, a cold room or a hot hold, the hours a
prepped sauce may be kept, the way an allergen order is flagged: **each comes
from the venue's own document, never from memory.** Regulations mostly say
*that* temperatures must be controlled, not *which* number a given venue
chose; the plan says which, and the plan is what the inspector audits. A
limit written from general knowledge reads exactly like a real one and will
be defended to a guest or an inspector as if it were.

## The version in force

**Cite the rule as it stood on the day of the incident**, not as it reads
today.

- A HACCP plan usually has a version and a "platnost od" date on its cover;
  cite both.
- **The Hospodskej connector returns a wiki article's text without a date or
  revision.** Cite the title and id, say *"text přečten <datum>; konektor
  neukazuje, kdy byl naposledy změněn"*, and ask the manager whether it read
  the same on the day.
- **Two versions in circulation** (the printed sheet on the cold-room door
  says 0 až 5 °C, the plan says do 4 °C) are recorded both, with which one
  staff actually worked to. That discrepancy is often the finding, not a
  nuisance.

## What is not the venue's rule

- **The Hospodskej hygiene checklist suggestions.** The Checklisty builder
  offers hygiene tasks with legal sources, and its own disclaimer says they
  do not replace the venue's HACCP plan. They are not readable through the
  connector and are never cited as the venue's rule.
- **A checklist task in Hospodskej** ("Změřit teploty") shows that a check
  is expected, not what limit applies.
- **What another venue does**, a supplier's habit, or "co se běžně dělá".

## When it cannot be found

**Never invent one.** Set `requirement_not_located: true`, leave
`requirement_cited` null, status `blocked`, and list what was searched:

> *"Pro teplotu v chladicím boxu jsem pravidlo nenašel. Prohledal jsem
> HACCP plán v3 (kapitoly 1 až 6), wiki (hledání „teplota", „lednice",
> „chlazení") a složku SOP. Plán uvádí limit pro příjem zboží, ne pro
> skladování v boxu. Buď ho máte jinde, nebo chybí. Do vyjasnění je zápis
> blokovaný: zadržení zboží a hledání v historii přesto proběhlo."*

That is a complete and useful outcome. **Blokace je normální výsledek**: the
skill refused to record a deviation against nothing and handed back one
answerable question. If the venue truly has no rule for it, that gap is
itself worth a corrective action in `root-cause`.

## Subjective findings

"Divně to voní", "maso je nějaké šedé", "chutná to kysele". These are real
observations from people who handle food all day. Capture them as observed,
set `is_subjective: true`, and cite the rule they touch (*"nepoužívat
suroviny se změněnými smyslovými vlastnostmi"*, if the plan says so). Do not
turn them into a measurement. Do ask whether something could be measured:
often a probe was a metre away and nobody used it.
