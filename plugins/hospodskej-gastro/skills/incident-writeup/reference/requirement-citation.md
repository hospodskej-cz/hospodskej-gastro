# Citing the rule

## What counts as a rule

A rule is **stated, checkable and locatable in a document the venue keeps**.
The locator each source needs:

- HACCP plan (systém kritických bodů): page and critical point, *"s. 7, KB 1
  Příjem zboží"*; SOP or allergen procedure: section.
- Sanitační řád: area and line; DDD protocol: date and item.
- Wiki article (`search_wiki`, `get_wiki_article`): title and id, paragraph.
- Supplier terms or order spec: clause or line.
- A regulation, only when read in this session: article, annex, chapter.

Each citation gives four things: **the document, the place in it, the
requirement in its own words, and the version in force on the day.**

## The number is the venue's

Temperatures, hours a sauce may be kept, how an allergen order is flagged:
**never from memory.** Regulations mostly say *that* temperatures must be
controlled, not *which* number a venue chose.

## The version in force

**Cite the rule as it stood on the day of the incident**, not as it reads
today.

- From a HACCP plan's cover cite the version and the "platnost od" date.
- **The connector returns a wiki article's text without a date or
  revision.** Cite the title and id, say *"text přečten <datum>; konektor
  neukazuje, kdy byl naposledy změněn"*, and ask the manager whether it read
  the same on the day.
- **Two versions in circulation** (the sheet on the cold-room door says 0 až
  5 °C, the plan says do 4 °C) are recorded both, with which one staff
  actually worked to. That discrepancy is often the finding.

## What is not the venue's rule

The Hospodskej hygiene checklist suggestions (their own disclaimer says they do
not replace the HACCP plan); a checklist task ("Změřit teploty"), which shows
that a check is expected, not what limit applies; what another venue does, a
supplier's habit, or "co se běžně dělá".

## When it cannot be found

**Never invent one.** Set `requirement_not_located: true`, leave
`requirement_cited` null, status `blocked`, and list what was searched:

> *"Pro teplotu v chladicím boxu jsem pravidlo nenašel. Prohledal jsem
> HACCP plán v3 (kapitoly 1 až 6), wiki (hledání „teplota", „lednice",
> „chlazení") a složku SOP. Plán uvádí limit pro příjem zboží, ne pro
> skladování v boxu. Buď ho máte jinde, nebo chybí. Do vyjasnění je zápis
> blokovaný: zadržení zboží a hledání v historii přesto proběhlo."*

If the venue truly has no rule for it, that gap is itself worth a corrective
action in `root-cause`.

## Subjective findings

"Divně to voní", "maso je nějaké šedé": capture as observed, set
`is_subjective: true`, and cite the rule they touch, if the plan has one. Do
not turn them into a measurement; do ask whether something could be measured.
