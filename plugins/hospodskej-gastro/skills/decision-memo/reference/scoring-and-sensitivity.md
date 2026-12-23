# Scoring and sensitivity

## Validate before computing anything

Hard constraints first, then the weights, then gaps: an option with a gap
stays out of the ranking until it is filled or the manager drops the
criterion; an average of the others never fills it. **Every criterion's
direction** is printed in the table header and checked against the computed
scores before totals: *"Cena: nižší je lepší, oprava za 38 000 Kč proto boduje
nejvýš. Ověřeno proti hlavičce."*

## Every score has a source and a basis

| Basis | What it is | Gastro example |
|---|---|---|
| `analysis` | A documented or measured result | Revenue on Tuesdays from `get_revenue`; an invoice price; a vendor's spec sheet ("až 200 šálků za hodinu"), labelled as the vendor's |
| `estimate` | A stated formula on stated inputs | Monday revenue = average of the last 8 Tuesdays × 0,8, the factor given by the owner |
| `judgment` | A named role's rating | "Dostupnost servisu: provozní, 4 z 5" |

The memo header counts them: *"Skóre: 6 analýza, 2 odhad, 4 úsudek."* A
judgment is never presented as analysis.

## Normalisation

- **Ratio, the default for measured criteria**: lower is better scores
  `best ÷ value`, higher is better scores `value ÷ best`.
- **Judgment scales**: divided by the scale's maximum (4 of 5 is 0,8).
- **Min-max only on request and never with fewer than about four options**: it
  turns any difference into 0 against 1 and can flip a ranking on the same
  data.

## The sensitivity method

**One weight at a time, across a plausible range, the others rescaled in
proportion so the sum stays 100.** This rescaling is part of the stated
method and printed as such; it is not the silent normalisation Step 2 forbids.
The default plausible range is each weight ± 15 percentage points (never below
0), in 1-point steps; the manager may set another. Add two regimes: **equal
weights**, and **each criterion dropped** in turn.

Report four findings, always:

1. **Does the winner change** anywhere in the range?
2. **Where does it flip**, with the actual numbers: *"při váze ceny 29 % a
   méně vyhrává A"*.
3. **Which criterion the decision rests on**: the one whose smallest change
   flips the winner.
4. **Which option never wins** under any weighting in the range: it can be
   dropped from further consideration.

### Ties within noise

A judgment score on a 1-5 scale is good to about half a point, which after
normalisation is ± 0,1, and times a 20 % weight is ± 0,02 on the total. An
estimate carries the range of its inputs. **When two totals differ by less
than the propagated noise, say they are tied**, and say what the
recommendation rests on instead, or hand the toss-up to the manager.

Oprava 0,673 against kávovar A 0,668 is a tie. The memo then states the
question the totals cannot answer (*"věříte starému stroji další tři zimy?"*)
and lists the residual risks of each.

## The memo's sections

| Section | Content |
|---|---|
| Doporučení | The option, plainly, in the first line, or "nerozhodné, rozhodněte vy" with why |
| Zdůvodnění | From the scored table, not re-argued from scratch |
| Citlivost | Stable, or fragile with the flip points |
| Vyřazené možnosti | Each with its cause: disqualified (the constraint), never won, or won only under other weights (which) |
| Zbývající rizika | What the recommended option still carries; never empty |
| Podklady | Sources per score, basis counts, the figures block |
