# Cost build-up

Seven lines, each carrying its source, its VAT basis and whether it is fixed
or per guest. Everything is computed in code and listed in the figures block
(`../../../shared/computed-figures.md`); the prose quotes the block.

## The lines

| # | Line | Fixed or per guest | Source | Never |
|---|---|---|---|---|
| 1 | Food per person | Per guest, per guest group | recipe-cost records × portions per person confirmed at G3 | Menu selling prices; a dish without a record |
| 2 | Drinks package | Per guest (package) or none (consumption) | recipe-cost of each drink × consumption per person from a named comparable or the manager | An invented consumption |
| 3 | Staff | Steps with headcount; prep and setup fixed | hours by role × `GASTRO_LABOUR_RATE` | Folded into food; anyone's wage |
| 4 | Room / rental | Fixed | Venue policy in setup | A fee the setup does not state |
| 5 | Extras | Fixed (decor, music, cleaning, rentals) or per guest (dortovné per person) | Supplier quote or invoice, with date | An undated quote |
| 6 | Service charge | % of a stated base | Setup, only if the venue uses one | Added because "venues do that" |
| 7 | Margin | On the stated base | `GASTRO_MARGIN_RULES`, else setup | Buried in another line |

**Food is costed per guest group.** The two vegans eat a different plate; a
child portion is its own record. Portions per person are what G3 confirmed
("2 chlebíčky, 1 tatarák..."), never a default buffet ratio.

**Drinks say which kind they are.** A per-person package (pivo, víno, nealko
18-24 h) is costed from consumption actually measured at a comparable event,
named and dated, or a figure the manager gives, labelled as theirs. A
consumption-based line means the guest pays what is drunk at menu prices: the
offer states the basis and an optional cap, and shows no invented total.

**Staff hours include the invisible ones**: kitchen prep from the afternoon,
setting up the room, the dishwasher who stays after the last guest, teardown.
Hours by role come from the comparable's attendance or the manager. Where the
venue's rule adds a person at a headcount ("třetí číšník od 46 hostů"), staff
is a step, not a slope.

## Fixed costs re-amortised at each headcount

Compute every headcount the guest gave. Fixed costs divide by each headcount;
per-guest lines multiply. Never the midpoint of a range.

Worked example: Bistro U Lípy, raut 23. 1. 2027, 40-50 guests including two
vegans, amounts in Kč bez DPH.

| Line | Basis | 40 hostů | 50 hostů |
|---|---|---|---|
| Food, standard guest | 173,00 / os. (5 recipe-cost records) | 38 × 173,00 | 48 × 173,00 |
| Food, vegan plate | 96,00 / os. (record veganský talíř) | 2 × 96,00 | 2 × 96,00 |
| Drinks package | 105,15 / os. (spotřeba akce 14. 11. 2025) | 40 × 105,15 | 50 × 105,15 |
| Food + drinks | computed | 10 972,00 | 13 753,50 |
| Room, decor, cleaning | 3 000 + 1 800 + 1 200 (setup, quote, quote) | 6 000,00 | 6 000,00 |
| Fixed per guest | computed | 150,00 | 120,00 |
| Subtotal per guest, before staff and margin | computed | 424,30 | 395,07 |
| Staff hours | kuchyně 2 × 7, obsluha 2 or 3 × 7,5, bar 1 × 7,5, myčka 1 × 7 | 43,5 h | 51,0 h |
| Staff hours per guest | computed | 1,09 h | 1,02 h |
| Staff cost | hours × `GASTRO_LABOUR_RATE` | computed | computed |

The rate's value is not printed in this example, on purpose: rates never
appear in sample data, and the internal sheet names the rate's source
(`GASTRO_LABOUR_RATE`, or setup confirmed by whom and when) beside the staff
cost (`../../../shared/secrets-and-rates.md`). With the rate unset, this table
is where the run stops: hours yes, no total, no per-person price.

## Margin

Applied after the cost lines, on a stated base: *"marže 25 % z čisté ceny
(GASTRO_MARGIN_RULES.event_min_margin_pct)"* means net price = cost ÷ (1 −
0,25). Say which base; margin on cost and margin on price differ by several
points at these levels. A price below the minimum is flagged with the gap per
guest, never silently raised and never refused.

**Displacement belongs beside the margin.** When the event takes a room that
earns on that weekday, the internal sheet shows the evening's usual net
revenue (`get_revenue`, same weekday, named weeks) next to the event's
contribution, so the manager compares like with like.

## VAT basis per line

Each line keeps the VAT rate of its own source: food and drinks from the POS
product setup (alcoholic and non-alcoholic drinks may differ from food), room,
extras and service charge from the accountant or setup. **No rate is typed
from memory.** A line without a stated rate is priced net, marked *"sazba DPH
neuvedena"*, and the gross total is blocked. A drinks package that mixes beer,
wine and soft drinks is split by rate on the internal sheet, because one
package price can carry two VAT rates.

## Rounding

Per-person prices are rounded by `GASTRO_MARGIN_RULES.rounding` or the
setup's rule, after VAT, and the rounding difference is shown on the internal
sheet. With no rule, the price is shown unrounded and the missing rule named.

## Checks before the offer is assembled

- Parts reconcile: food + drinks + staff + room + extras + service charge +
  margin equals the net total at each headcount, to the haléř.
- Every recipe-cost record cited is `firm`, or its placeholder is named.
- Every extras quote has a date and is inside its validity.
- Every headcount the guest gave has a column.
