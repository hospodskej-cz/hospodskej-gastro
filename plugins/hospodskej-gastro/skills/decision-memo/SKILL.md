---
name: decision-memo
description: "Turns a choice between options (two coffee machines, a new POS, opening on Mondays, a second supplier, a staffing model) into a weighted comparison and a decision memo. Stops and reports when weights do not sum to 100 instead of normalising silently, requires every option scored on every criterion with a cited source and never imputes a missing score, states each criterion's direction, and disqualifies an option that breaks a hard constraint rather than scoring it low. Runs a sensitivity analysis every time: where the winner flips, which criterion the decision rests on, which option never wins, which totals tie within noise. Names the winner's residual risks, recommends, and leaves the decision to a person. Consumes a menu scenario manifest when one exists. Use when someone says \"porovnej možnosti\", \"který kávovar koupit\", \"vyplatí se otevírat v pondělí?\", \"máme přejít na jinou pokladnu?\", \"druhý dodavatel, ano nebo ne\", \"compare these options\", \"write a decision memo\"."
compatibility: "Requires none. Reads options, criteria and weights from the conversation or a spreadsheet, supplier-bid records from supplier-sourcing, a menu-scenario-manifest from menu-engineering, and, where the Hospodskej connector is live, get_revenue, get_sales_forecast, list_shifts and list_invoices for venue figures that score a criterion. Without a connector it runs from a filled-in matrix and pasted figures, and labels judgment as judgment throughout."
---

# Decision Memo

Venue decisions get made at the bar on a Tuesday afternoon: "ten kávovar je
levnější", "otevřeme v pondělí, lidi se ptají", "zkusíme druhého dodavatele
masa". When someone does build a weighted table, it usually has weights that
add up to 110, an empty cell read as zero, purchase price scored so that
higher wins, and a machine that needs a three-phase socket the bar does not
have scored 2 of 5 on "instalace" instead of being ruled out. Nobody asks
what happens if the team's day off mattered a little more, and the winner was
decided by where a slider happened to sit.

This skill does the assembly honestly: it validates the matrix, computes the
totals in code, runs the sensitivity analysis every time, and writes a memo a
manager can defend to the owner or the bank. **It does not invent analysis**:
a score comes from a quote, a spec sheet, the venue's own data, or a named
person's judgment labelled as judgment. And **it recommends; a person
decides.**

**Quick start**

```
→ Frame it: the decision, options (always including "beze změny"), criteria with direction, hard constraints
→ Weights sum to 100? Else report and stop. Never normalised silently
→ Every option on every criterion, each score with source and basis. A gap is a gap, never imputed
→ Hard constraints first. A breach disqualifies, never scores low
→ Normalise inconsistent scales and show it. Totals and ranks in code
→ Sensitivity, every time: flips, the decisive criterion, never-winners, ties within noise
→ Memo: recommendation, reasoning, sensitivity, ruled-out options with cause, residual risks
→ Recommend. A person decides
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: the memo template if there is one, opening hours, stations and
equipment, labour rate source.

| Input | Source | Form |
|---|---|---|
| Options, criteria, weights, directions, hard constraints | The manager, in conversation, or a spreadsheet | Conversation, XLSX |
| Supplier or vendor offers | Quotes, spec sheets; `supplier-sourcing` | Files, `../../shared/contracts/supplier-bid.md` |
| Menu variants | `menu-engineering` | `../../shared/contracts/menu-scenario-manifest.md` |
| Venue figures for a criterion | `get_revenue`, `get_sales_forecast`, `list_shifts`, `list_invoices` | Connector |
| Labour cost | `GASTRO_LABOUR_RATE` × planned hours | Env, config |
| Hard constraints | Lease, licence, electrical revision, floor plan, contracts, or the manager's statement | Documents |
| Memo template | Venue setup | Template |

## Workflow

### Step 1 — Frame the decision

**State what is being decided, by whom, by when, and include the status quo as
an option.** "Beze změny" (keep the old espresso machine and repair it, stay
closed on Mondays, keep one meat supplier) is almost always a real option, and
leaving it out makes every new option look necessary.

**Every criterion states its direction before any total is computed**: lower
is better (purchase price, cost per shot, energy, noise, delivery lead time),
higher is better (cups per hour at peak, contribution, service availability).
A direction entered backwards produces a perfectly normal-looking table that
recommends the most expensive machine.

**Hard constraints are listed apart from criteria**: the machine must fit the
70 cm counter, the bar has 230 V only, the lease forbids music after 22:00,
the POS must export to the accountant's system. Each one is located in a
document or stated by the manager; a legal requirement nobody can locate is
marked `requirement_not_located` and asked about, never asserted.

### Step 2 — Validate the weights

**Weights must sum to 100. If they do not, report it and stop.** *"Váhy dávají
dohromady 110 %, ne 100. Kterou mám snížit?"* Silently rescaling to 100
answers a question nobody asked: 110 may be a typo, or a sign that something
was meant to be left out.

### Step 3 — Score every cell, with a source

**Every option on every criterion, each score with its source and its basis**:
`analysis` (a measured or documented result: the venue's own revenue, an
invoice, a technician's measurement), `estimate` (computed by a stated formula
from stated inputs), or `judgment` (a named role's rating, for example
"šéfkuchař, 4 z 5"). A vendor's claim ("až 200 šálků za hodinu") is
`analysis` of the vendor's document, labelled as the vendor's.

**A missing score is a gap, never a zero and never imputed.** An option with a
gap is not ranked; it is listed with the missing cell and what would supply
it. *"Pondělí nemá v datech žádnou historii, protože je zavřeno. Odhad tržby
z úterků je odhad (vzorec a úterky uvedeny), ne data."* Read
`reference/scoring-and-sensitivity.md`.

**From a menu scenario manifest**: each variant is an option, the base
`V-000` is the status quo, `margin_delta_vs_base_net` scores a contribution
criterion with basis `estimate`, `blocked` or `skipped` variants are listed as
unevaluated, and the manifest's line *"jak se změní prodeje, nevíme"* goes
into the residual risks word for word.

### Step 4 — Hard constraints disqualify

**An option that breaks a hard constraint leaves the ranking** and appears in
its own list with the constraint named. Folded into the ranking as a low
score, it can still win on everything else, and someone skimming the table
orders a machine the bar cannot power. *"Kávovar C vyřazen: potřebuje 400 V,
na baru je jen 230 V (revize elektro 3/2025). Není to nízké skóre, je to
vyřazení."*

### Step 5 — Normalise, total, rank

**Inconsistent scales are normalised and the normalisation is shown** beside
the raw value: ratio normalisation by default, judgment scales divided by
their maximum. Weighted totals and ranks are computed in code, each cell
showing its contribution, with an explicit rank column
(`../../shared/computed-figures.md`).

### Step 6 — Sensitivity, every time

**Never optional, however clear the ranking looks.** Vary each weight across a
plausible range and report where the winner flips, which criterion the
decision actually rests on, any option that never wins, and any totals closer
than the scores' own precision. A stable result is a finding too, and the one
that lets the owner sign without re-running the numbers.

*"Při zadaných vahách vychází oprava starého kávovaru (0,673) a kávovar A
(0,668) prakticky stejně: rozdíl je menší než nejistota hodnocení servisu.
Rozhodnutí stojí na váze ceny: při 30 % vyhrává oprava, při 29 % kávovar A.
Kávovar B vyhraje jen tehdy, když kapacitě ve špičce dáte aspoň 36 %."*

### Step 7 — Write the memo

**Recommendation in the first line, then the reasoning, the sensitivity
finding, the ruled-out options each with its cause, and the residual risks.**
Residual risks are not optional: every option carries some, including the
winner (a technician two hours away, a supplier not yet tested in December,
staff who have not used the new POS on a Friday night). When the scores are
within noise, the memo says so and states what the recommendation rests on
instead, or that it is a toss-up for the manager to call.

## Approval gates

Per `../../shared/approval-gates.md`: **the memo recommends; the manager or
owner decides.** Nothing is ordered, bought, signed or changed. A decision is
recorded only on the person's own words, and the skill asks *"Koho mám uvést
jako toho, kdo rozhodl?"* A memo meant for someone outside the venue (a bank,
a landlord) is an outbound document: printed in full, checked for internal
rates and other parties' names, and sent by a person.

## Output

Per `../../shared/replies.md`: the memo printed in full and saved as
`rozhodnuti-<tema>-<YYYY-MM-DD>.docx` in the venue's template (else a neutral
structure, the missing template named); the scored comparison as
`.xlsx` with the figures block; the reply leads with the recommendation, the
sensitivity finding in one sentence, the top residual risk, and *"Rozhodnutí
je na vás."*

## Edge cases and failure modes

- **Two criteria count the same thing** (purchase price and five-year cost):
  flag the overlap and ask which stays.
- **Leasing against purchase**: compared over a stated horizon, with interest
  and fees only as the offers state them.
- **A staffing model**: roles and hours, never named people; labour from
  `GASTRO_LABOUR_RATE`, never wages; no option may block staff from clocking
  in or serving.
- **Opening on Mondays**: staff rest is a criterion scored by judgment; a
  labour-law constraint must be located in a document to be hard.
- **All scores are judgment**: the comparison runs and says so throughout.
- **The manager wants a fixed winner**: the memo still reports the
  sensitivity; it does not tune weights to reach an answer.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Venue figures from exports or the manager, labelled |
| A score for some option | Gap reported, option not ranked, never imputed |
| All analysis | Judgment-based comparison, labelled throughout |
| Menu scenario manifest | Options from the conversation |
| `GASTRO_LABOUR_RATE` | Labour criteria in hours only, or unscored, said so |
| Memo template | Neutral structure, the missing template named |
| Code execution | *"Spočítáno čtením, ne výpočtem — ověřte."*, sensitivity limited and said so |

## Chain position

**Not part of a named chain.** Consumes the **menu-scenario-manifest** from
`menu-engineering` and **supplier-bid** records from `supplier-sourcing`.

## Reference files

| File | Load when |
|---|---|
| `reference/scoring-and-sensitivity.md` | Steps 2 to 7: validation, scoring basis, normalisation, the sensitivity method, noise, the memo's sections |
| `../../shared/contracts/menu-scenario-manifest.md` | Step 3, when the options are menu variants |
| `../../shared/computed-figures.md` | Steps 5 and 6: totals and sweeps in code |
| `../../shared/approval-gates.md` | Recording a decision |
