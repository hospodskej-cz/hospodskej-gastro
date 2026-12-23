# Cost build-up

Every line carries its source, its VAT basis and whether it is fixed or per
guest, and is computed in code (`../../../shared/computed-figures.md`).

## The lines

| # | Line | Fixed or per guest | Source | Never |
|---|---|---|---|---|
| 1 | Food per person | Per guest, per guest group | recipe-cost records × portions per person confirmed at G3 | Menu selling prices; a default buffet ratio; a dish without a record |
| 2 | Drinks package | Per guest (package) or none (consumption) | recipe-cost of each drink × consumption per person from a named comparable or the manager | An invented consumption |
| 3 | Staff | Steps with headcount; prep and setup fixed | hours by role × `labour_rate` | Folded into food; anyone's wage |
| 4 | Room / rental, or a minimum spend | Fixed | Venue policy in setup | A fee the setup does not state |
| 5 | Extras | Fixed (decor, music, cleaning, rentals) or per guest (dortovné per person) | Supplier quote or invoice, with date | An undated quote |
| 6 | Service charge | % of a stated base | Setup, only if the venue uses one | Added because "venues do that" |
| 7 | Margin | On the stated base | `margin_rules`, else setup | Buried in another line |

**Food is costed per guest group.** The two vegans eat a different plate; a
child portion is its own record.

**Drinks say which kind they are.** A per-person package names and dates the
comparable event its consumption comes from, or labels the figure as the
manager's. A consumption-based line means the guest pays what is drunk at menu
prices: the offer states the basis and an optional cap, and shows no invented
total.

**Staff hours include the invisible ones**: kitchen prep, setup, the
dishwasher after the last guest, teardown. Hours by role come from the
comparable's attendance or the manager. Where the venue's rule adds a person
at a headcount ("třetí číšník od 46 hostů"), staff is a step, not a slope.

## Fixed costs re-amortised at each headcount

Fixed costs divide by each headcount the guest gave; per-guest lines multiply:
38 × 173,00 + 2 vegans × 96,00 + 40 × 105,15 drinks = 10 972,00 Kč, plus
6 000,00 Kč fixed, is 424,30 Kč per guest at 40; at 50 it is 395,07 Kč.

The internal sheet names the labour rate's source (`labour_rate`, or setup
confirmed by whom and when) beside the staff cost.

## Margin

Applied after the cost lines, on a stated base: *"marže 25 % z čisté ceny
(margin_rules.event_min_margin_pct)"* means net price = cost ÷ (1 −
0,25). Say which base; margin on cost and margin on price differ by several
points at these levels.

**Displacement belongs beside the margin.** When the event takes a room that
earns on that weekday, the internal sheet shows the evening's usual net
revenue (`get_revenue`, same weekday, named weeks) next to the event's
contribution.

## VAT basis per line

Alcoholic and non-alcoholic drinks may carry different rates from food: a
drinks package that mixes them is split by rate on the internal sheet.

## Rounding

Per-person prices are rounded by `margin_rules.rounding` or the
setup's rule, after VAT, and the rounding difference is shown on the internal
sheet. With no rule, the price is shown unrounded and the missing rule named.

## Checks before the offer is assembled

- Parts reconcile: food + drinks + staff + room + extras + service charge +
  margin equals the net total at each headcount, to the haléř.
- Every extras quote has a date and is inside its validity.
