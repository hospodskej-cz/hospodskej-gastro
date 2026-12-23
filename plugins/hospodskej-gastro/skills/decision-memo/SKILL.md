---
name: decision-memo
description: "Turns a choice between options (two coffee machines, a new POS, opening on Mondays, a second supplier, a staffing model) into a weighted comparison and a decision memo. Stops and reports when weights do not sum to 100 instead of normalising silently, requires every option scored on every criterion with a cited source and never imputes a missing score, states each criterion's direction, and disqualifies an option that breaks a hard constraint rather than scoring it low. Runs a sensitivity analysis every time: where the winner flips, which criterion the decision rests on, which option never wins, which totals tie within noise. Names the winner's residual risks, recommends, and leaves the decision to a person. Consumes a menu scenario manifest when one exists. Use when someone says \"porovnej možnosti\", \"který kávovar koupit\", \"vyplatí se otevírat v pondělí?\", \"máme přejít na jinou pokladnu?\", \"druhý dodavatel, ano nebo ne\", \"compare these options\", \"write a decision memo\"."
compatibility: "Requires none. Reads options, criteria and weights from the conversation or a spreadsheet, supplier-bid records from supplier-sourcing, a menu-scenario-manifest from menu-engineering, and, where the Hospodskej connector is live, get_revenue, get_sales_forecast, list_shifts and list_invoices for venue figures that score a criterion. Without a connector it runs from a filled-in matrix and pasted figures, and labels judgment as judgment throughout."
---

# Decision Memo

Validates a weighted comparison, computes it in code, tests how stable it is,
and writes a memo a manager can defend to the owner or the bank. **It does not
invent analysis**, and **it recommends; a person decides.**

**Quick start**

```
→ Options (always including "beze změny"), criteria with direction, hard constraints
→ Weights not at 100, or a missing score: report, never fix silently
→ A hard-constraint breach disqualifies. Sensitivity, every time
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: the memo template if there is one, opening hours, stations and
equipment, labour rate source.

| Input | Source |
|---|---|
| Options, criteria, weights, directions, hard constraints | The manager, in conversation, or a spreadsheet |
| Supplier or vendor offers | Quotes, spec sheets; `supplier-sourcing`, `../../shared/contracts/supplier-bid.md` |
| Menu variants | `menu-engineering`, `../../shared/contracts/menu-scenario-manifest.md` |
| Venue figures for a criterion | `get_revenue`, `get_sales_forecast`, `list_shifts`, `list_invoices` |
| Labour cost | `labour_rate` × planned hours |

## Workflow

### Step 1 — Frame the decision

**State what is being decided, by whom, by when, and include the status quo as
an option.** "Beze změny" (repair the old espresso machine, stay closed on
Mondays) is almost always a real option.

**Every criterion states its direction before any total is computed**: lower
is better (purchase price, energy, noise, delivery lead time) or higher is
better (cups per hour at peak, contribution, service availability).

**Hard constraints are listed apart from criteria**: the machine must fit the
70 cm counter, the bar has 230 V only. Each one is located in a document
(lease, licence, electrical revision, floor plan, contract) or stated by the
manager; a legal requirement nobody can locate is marked
`requirement_not_located` and asked about, never asserted.

### Step 2 — Validate the weights

**Weights must sum to 100. If they do not, report it and stop**, never rescale
silently: *"Váhy dávají dohromady 110 %, ne 100. Kterou mám snížit?"*

### Step 3 — Score every cell, with a source

**Every option on every criterion, each score with its source and its basis**
(`analysis`, `estimate`, `judgment`). Read
`reference/scoring-and-sensitivity.md`.

**A missing score is a gap, never a zero and never imputed.** An option with a
gap is not ranked; it is listed with the missing cell and what would supply
it. *"Pondělí nemá v datech žádnou historii, protože je zavřeno. Odhad tržby
z úterků je odhad (vzorec a úterky uvedeny), ne data."*

**From a menu scenario manifest**: each variant is an option, the base
`V-000` is the status quo, `margin_delta_vs_base_net` scores a contribution
criterion with basis `estimate`; the contract's *Missing behaviour for the
consumer* says what blocks a row and what goes into the residual risks.

### Step 4 — Hard constraints disqualify

**An option that breaks a hard constraint leaves the ranking** and appears in
its own list with the constraint named. *"Kávovar C vyřazen: potřebuje 400 V,
na baru je jen 230 V (revize elektro 3/2025). Není to nízké skóre, je to
vyřazení."*

### Step 5 — Normalise, total, rank

**Inconsistent scales are normalised and the normalisation is shown** beside
the raw value. Weighted totals and ranks are computed in code, each cell
showing its contribution, with an explicit rank column.

### Step 6 — Sensitivity, every time

**Never optional, however clear the ranking looks**, and reported by the
method in the reference; a stable result is a finding too.

*"Při zadaných vahách vychází oprava starého kávovaru (0,673) a kávovar A
(0,668) prakticky stejně: rozdíl je menší než nejistota hodnocení servisu.
Rozhodnutí stojí na váze ceny: při 30 % vyhrává oprava, při 29 % kávovar A.
Kávovar B vyhraje jen tehdy, když kapacitě ve špičce dáte aspoň 36 %."*

### Step 7 — Write the memo

**Recommendation in the first line**, then the sections the reference lists.
Every option carries residual risks, including the winner (a technician two
hours away, staff who have not used the new POS on a Friday night).

## Approval gates

Per `../../shared/approval-gates.md`: **the memo recommends; the manager or
owner decides.** Nothing is ordered, bought, signed or changed. A decision is
recorded only on the person's own words, and the skill asks *"Koho mám uvést
jako toho, kdo rozhodl?"* A memo meant for someone outside the venue (a bank,
a landlord) is an outbound document: checked for internal rates and other
parties' names, and sent by a person.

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
- **A staffing model**: roles and hours, never named people.
- **Opening on Mondays**: staff rest is a criterion scored by judgment; a
  labour-law constraint must be located in a document to be hard.
- **All scores are judgment**: the comparison runs and says so throughout.
- **The manager wants a fixed winner**: the memo still reports the
  sensitivity; it does not tune weights to reach an answer.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Venue figures from exports or the manager, labelled |
| `labour_rate` | Labour criteria in hours only, or unscored, said so |
| Code execution | Sensitivity limited and said so (`../../shared/computed-figures.md`) |

## Chain position

**Not part of a named chain.** Consumes the **menu-scenario-manifest** from
`menu-engineering` and **supplier-bid** records from `supplier-sourcing`.

## Reference files

- `reference/scoring-and-sensitivity.md`: Steps 2 to 7
- `../../shared/computed-figures.md`: Steps 5 and 6, totals and sweeps in code
