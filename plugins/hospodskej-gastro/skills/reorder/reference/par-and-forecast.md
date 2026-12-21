# Pars, forecast and the order quantity

Steps 3 and 4 of `reorder`. How much to order from one supplier for one
delivery, computed in code, with every input named.

## Definitions

| Term | Meaning here |
|---|---|
| **Base unit** | The stock item's unit (kg, l, ks). Every quantity below is in it |
| **Par (minimum)** | The stock the venue wants left when the next delivery arrives. **The only buffer**, set by the manager, visible on the item |
| **Maximum** | A cap from the item or the storage the setup states (one cold room shelf, 6 kegs in the cellar) |
| **Window** | From this order's delivery to the following delivery of the same supplier, counted in the venue's open days |
| **Usable stock** | On hand now (book stock since the last count), never below zero |
| **On order** | Lines of earlier orders the manager confirmed as sent and that are not yet delivered |
| **Pack** | The unit the supplier sells, with its size as the supplier states it |

In Hospodskej the par is the item's minimum quantity. Its own low-stock list
also flags an item that is above its minimum but, at the last 14 days' usage
rate, will run out before the supplier's lead time plus a day
(`depleting_fast`). That reason is shown next to the line; it does not change
the formula.

## The formula

```
need     = demand_window + par - usable_stock - on_order
order    = ceil(need / pack_size) * pack_size        (only when need > 0)
leftover = order - need                               (shown, so overshoot is visible)
```

- `need <= 0`: nothing to order; the line is omitted, not shown as 0.
- **No par**: no line. *"bez minima, nenavrhuji"* in the side list.
- **No pack size stated by the supplier**: `order = need` in the base unit,
  flagged *"balení u dodavatele neuvedeno"*.
- **A supplier minimum per item** (a whole karton, a 5 kg minimum): applied
  after rounding and named.
- **Maximum**: `order` is capped so `usable_stock + on_order + order <= max`;
  the cap is stated with what it cut.

## Demand over the window

Use the first method that has data, per item, and label which one each line
used.

**1. Forecast exploded through recipes** (what Hospodskej's nightly scan does).
For each open day in the window: forecast covers from `get_sales_forecast` ×
each dish's share of the sales mix × the recipe quantity of this item ×
the recipe's waste factor (a multiplier: 1,05 means 5 % loss). Semi-finished
items (a stock, a sauce, pre-fried chips) are exploded down to what is bought.
A recipe line whose unit cannot be converted to the item's unit is skipped and
listed, never guessed. A dish with no recipe contributes nothing and is listed:
that gap is the commonest reason an order comes out short.

**2. Usage history.** Average daily usage (consumption and recorded waste) over
the last 14 days × open days in the window. Hospodskej's low-stock rate uses
the same 14 days. A week with a closure or a one-off event in it is named, not
silently averaged in.

**3. Par only.** No forecast, no recipes, no movements: order back up to par
and say that demand was not estimated.

**Events** are added on top, only with a confirmed headcount: headcount × the
event menu's recipe quantities × waste factor, or the quantities the event
offer itself states (a buffet priced per kilo). An unconfirmed event is listed
with what it would add.

### The forecast is used as given

- **The point value**, never the top of the range. The range is shown so the
  manager can choose a different number, and that choice is recorded as theirs.
- **No hidden multipliers.** Weather, a holiday or a match nearby in the
  forecast context are already in the forecast or they are context; they are
  never applied a second time.
- **Closed days** come from opening hours in setup. A day with no forecast
  uses method 2 for that day, labelled.
- **A stale forecast** (computed before a big booking was made) is named, and
  the booking is added as an event, not by raising the forecast.

## Expiring stock

Batches from `list_expiring_stock` that expire inside the window count as
usable stock and are flagged *"nejdřív spotřebovat: smetana 6 l, expirace 21.
12."*. They raise the order only when the manager says they will be written
off, and then by exactly that quantity.

## Worked example

Bistro U Lípy, Makro, order today 20. 12. by 14:00, delivery 21. 12.; next
delivery 23. 12.; Monday closed, so the window is 21. and 22. 12. (2 open
days). All figures from code; values here are illustrative.

| Item | Method | Demand | Par | Usable | On order | Need | Pack | Order | Leftover |
|---|---|---|---|---|---|---|---|---|---|
| Rajčata (kg) | usage 3,1 kg/day × 2 | 6,2 | 5,0 | 4,2 | 0 | 7,0 | bedna 5 kg | 10,0 (2 bedny) | 3,0 |
| Hovězí zadní (kg) | recipes: 142 + 138 covers; plus wedding 80 × 0,18 × 1,05 | 9,8 + 15,1 | 3,0 | 6,5 | 0 | 21,4 | vak cca 4 kg | balení neuvedeno: 21,4 kg | |
| Smetana 31 % (l) | usage 1,4 l/day × 2 | 2,8 | 2,0 | 6,0 (expirace 21. 12.) | 0 | none | | nic | |
| Bazalka (ks) | | | none | 2 | | | | bez minima, nenavrhuji | |

The beef line is held as *"balení u dodavatele neuvedeno"* because "cca 4 kg"
is not a stated size; the manager either orders 21,4 kg as weight or tells the
skill the pack. The wedding's 15,1 kg is shown as its own part so it can be
removed if the event moves.

## Figures block lines

Every order line contributes: demand (method, inputs, days), par, usable stock
with its count date, on order with the order it came from, need, pack, order,
leftover. Supplier totals (lines, packs, expected cost bez DPH from the last
prices paid) are computed from the same rows and appear only in the internal
block.
