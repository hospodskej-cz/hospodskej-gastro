# The popularity × contribution margin matrix

Two measures per dish, one section at a time, both from the same computation.

## Popularity

**Share of units** = units sold of the dish ÷ units sold of all classified
dishes in the section, over the window.

**Threshold, the 70 % rule**: a dish is popular when its share is at least
70 % of an equal share, that is `0,70 × (1 ÷ N)`, where N is the number of
classified dishes in the section. With 4 mains the threshold is 17,5 %; with
10 it is 7 %. The venue may choose another factor (stated in setup, or by the
manager in the run); the report prints which threshold was used and where it
came from.

**Why 70 % and not 100 %**: with an equal-share threshold, about half of any
menu would be "unpopular" by construction. The 70 % rule marks a dish as
unpopular only when it sells clearly below its fair share.

Excluded dishes (no recipe, no cost, daily offer, short history not agreed)
are **not** in N and not in the denominator, and the report says how many
units sat in them, so the reader sees how much of the section went
unclassified.

## Contribution margin

**Per dish** = realised net price − cost per portion bez DPH, in Kč.

**Section average** = the **weighted** average: Σ(CM × units) ÷ Σ units over
classified dishes. A simple average of the dishes' margins lets a dish that
sold eight portions pull the bar as hard as one that sold five hundred.

A dish is high-margin when its CM is at or above the weighted average.

**Ties at a threshold**: "at or above" counts as high, on both axes, and a
dish within 0,5 percentage points or 2 Kč of a line is marked *"na hraně"*
so nobody reorganises a menu around a rounding difference.

## The four classes

| Class (internal) | Czech name in outputs | Popular | Margin | What it usually calls for |
|---|---|---|---|---|
| Star | **Tahoun** | yes | high | Keep it, keep it consistent, keep its spot on the card; check that it is never 86'd on busy days |
| Plowhorse | **Dříč** | yes | low | Look at portion, cost or a cheaper side before the price; a small price rise is an option, its effect on sales is unknown |
| Puzzle | **Hádanka** | no | high | Make it easier to choose: better place on the card, a clearer name, staff recommending it, the morning brief's sales line |
| Dog | **Propadák** | no | low | Rework or remove, unless it serves a purpose the numbers do not see (the only vegan main, the kids' dish, the allergen-safe option) |

"What it usually calls for" is a suggestion, printed as such. The decision is
the manager's and the chef's.

## Small sections

With 3 dishes or fewer the matrix degenerates: one dish moving a few portions
swaps classes. **Say so and show the numbers without classes**, or ask whether
to merge the section with a comparable one (for example two dessert lists).
Never classify a section of one.

## Grain and window, always stated

Every class table carries in its header: the section, the grain (dish, or dish
× daypart), the window as business days with the boundary, the sales source and
its freshness, the exclusions with counts, the threshold and its source, the
weighted average CM.

*"Hlavní jídla, po jídlech, 17. 11.-14. 12. 2026 (28 provozních dní, hranice
dne 04:00), export Dotykačka z 15. 12. 08:10. Bez personálky (31 porcí) a
storen (12). Práh 17,5 % (pravidlo 70 %, výchozí), průměrný příspěvek
134,65 Kč bez DPH."*

## Worked numbers

Section: four mains with recipe costs, 1 445 units.

| Dish | Units | Share | Net price | Cost | CM | Class |
|---|---|---|---|---|---|---|
| Smažený sýr | 520 | 35,99 % | 177,68 | 48,90 | 128,78 | Dříč |
| Guláš s knedlíkem | 412 | 28,51 % | 195,54 | 70,19 | 125,35 | Dříč |
| Svíčková na smetaně | 365 | 25,26 % | 222,32 | 84,10 | 138,22 | Tahoun |
| Vepřová panenka | 148 | 10,24 % | 293,75 | 121,40 | 172,35 | Hádanka |

Threshold 17,5 %, weighted average CM 134,65 Kč. All values in Kč bez DPH,
computed in code; net prices from POS gross prices with each product's VAT
rate from the POS product setup.
