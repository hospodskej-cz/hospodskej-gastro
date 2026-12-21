# Scoring and sensitivity

## Validate before computing anything

- **Weights sum to 100**, or the run reports the total and stops. No silent
  rescaling.
- **Every option has a score on every criterion.** A gap is reported (option,
  criterion, what would supply it) and the option is left out of the ranking
  until the gap is filled or the manager drops the criterion. Never a zero,
  never an average of the others.
- **Every criterion has a direction**, printed in the table header and
  checked against the computed scores before totals: *"Cena: nižší je lepší,
  oprava za 38 000 Kč proto boduje nejvýš. Ověřeno proti hlavičce."*
- **Hard constraints are checked first** and their breaches leave the
  ranking.

## Every score has a source and a basis

| Basis | What it is | Gastro example |
|---|---|---|
| `analysis` | A documented or measured result | Revenue on Tuesdays from `get_revenue`; a supplier's price from an invoice; a vendor's spec sheet, labelled as the vendor's |
| `estimate` | A stated formula on stated inputs | Monday revenue = average of the last 8 Tuesdays × 0,8, the factor given by the owner |
| `judgment` | A named role's rating | "Dostupnost servisu: provozní, 4 z 5" |

The memo header counts them: *"Skóre: 6 analýza, 2 odhad, 4 úsudek."* A
judgment score presented as analysis is the failure this table prevents.

## Normalisation

Scores arrive on different scales (Kč, cups per hour, 1-5). Before weighting,
convert to one scale and print raw and normalised side by side.

- **Ratio, the default for measured criteria**: lower is better scores
  `best ÷ value`, higher is better scores `value ÷ best`, so proportions
  survive.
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

Report four findings, always, even when they are boring:

1. **Does the winner change** anywhere in the range?
2. **Where does it flip**, with the actual numbers: *"při váze ceny 29 % a
   méně vyhrává A"*.
3. **Which criterion the decision rests on**: the one whose smallest change
   flips the winner.
4. **Which option never wins** under any weighting in the range: it can be
   dropped from further consideration rather than carried as a hedge.

### Ties within noise

Totals are only as precise as their inputs. A judgment score on a 1-5 scale is
good to about half a point, which after normalisation is ± 0,1, and times a
20 % weight is ± 0,02 on the total. An estimate carries the range of its
inputs. **When two totals differ by less than the propagated noise, say they
are tied**, and say what the recommendation rests on instead, or hand the
toss-up to the manager. A ranked table with two rows inside their noise is
ordered on paper and meaningless in practice.

## Worked example: espresso machine

Bistro U Lípy, weights 30 / 30 / 20 / 20. Option C (needs 400 V, the bar has
230 V per the electrical revision of 3/2025) is disqualified and not ranked.

| Option | Cena (nižší lepší) | Kapacita šálků/h (vyšší lepší) | Servis 1-5 (vyšší lepší) | Energie kWh/den (nižší lepší) | Total | Rank |
|---|---|---|---|---|---|---|
| Oprava starého (beze změny) | 38 000 Kč, nabídka servisu → 1,000 | 90, měřeno obsluhou → 0,450 | 2, provozní → 0,400 | 12,0, měřeno → 0,792 | 0,673 | 1 |
| Kávovar A | 89 000 Kč, nabídka → 0,427 | 120, výrobce → 0,600 | 4, provozní → 0,800 | 9,5, výrobce → 1,000 | 0,668 | 2 |
| Kávovar B | 142 000 Kč, nabídka → 0,268 | 200, výrobce → 1,000 | 3, provozní → 0,600 | 14,0, výrobce → 0,679 | 0,636 | 3 |

Sensitivity, one weight at a time, others rescaled:

- Cena: oprava wins from 30 % up; A at 13-29 %; B at 12 % and below.
- Kapacita: oprava up to 32 %; A at 33-35 %; B from 36 %.
- Servis: oprava up to 21 %; A from 22 %.
- Energie: oprava up to 21 %; A from 22 %.

Findings: **the result is fragile**; a one or two point change in any weight
moves the winner. Oprava and A differ by 0,005, inside the ± 0,02 noise of the
servis judgment alone: **a tie**. Every option wins somewhere in the plausible
range, so none can be dropped. The memo therefore does not rest on the
totals: it states the question the totals cannot answer (*"věříte starému
stroji další tři zimy?"*) and lists the residual risks of each, for the owner
to decide.

## The memo's sections

| Section | Content |
|---|---|
| Doporučení | The option, plainly, in the first line, or "nerozhodné, rozhodněte vy" with why |
| Zdůvodnění | From the scored table, not re-argued from scratch |
| Citlivost | Stable, or fragile with the flip points |
| Vyřazené možnosti | Each with its cause: disqualified (the constraint), never won, or won only under other weights (which) |
| Zbývající rizika | What the recommended option still carries; never empty |
| Podklady | Sources per score, basis counts, the figures block |

**The bar it has to clear**: a memo the manager would put their name on in
front of the owner, not a printout of a table with a sentence on top.
