# Pars, forecast and the order quantity

Steps 3 and 4 of `reorder`: the quantity from one supplier for one delivery,
computed in code. Every quantity is in the stock item's base unit (kg, l, ks).

## Definitions

| Term | Meaning here |
|---|---|
| **Par (minimum)** | The stock the venue wants left when the next delivery arrives, set by the manager; in Hospodskej the item's minimum quantity |
| **Maximum** | A cap from the item or the storage the setup states |
| **Window** | From this order's delivery to the following delivery of the same supplier, in the venue's open days |
| **Usable stock** | On hand now (book stock since the last count), never below zero |
| **Pack** | The unit the supplier sells, with its size as the supplier states it ("vak cca 4 kg" is not a stated size) |

Hospodskej's `depleting_fast` means an item above its minimum that, at the last
14 days' usage rate, will run out before the supplier's lead time plus a day. It
is shown next to the line and does not change the formula.

## The formula

```
need     = demand_window + par - usable_stock - on_order
order    = ceil(need / pack_size) * pack_size        (only when need > 0)
leftover = order - need                               (shown, so overshoot is visible)
```

- `need <= 0`: the line is omitted, not shown as 0.
- **A supplier minimum per item** (a whole karton, 5 kg): applied after rounding
  and named.
- **Maximum**: `order` is capped so `usable_stock + on_order + order <= max`,
  flagged with what the cap cut.

## Demand over the window

Per item, use the first method that has data and label it on the line.

**1. Forecast exploded through recipes** (Hospodskej's nightly method). For each
open day in the window: forecast covers × each dish's share of the sales mix ×
the recipe quantity of this item × the recipe's waste factor (a multiplier:
1,05 means 5 % loss). Semi-finished items (a stock, a sauce) are exploded down
to what is bought. A recipe line whose unit cannot be converted is skipped and
listed, never guessed. A dish with no recipe contributes nothing and is listed:
it is the commonest reason an order comes out short.

**2. Usage history.** Average daily usage (consumption and recorded waste) over
the last 14 days × open days in the window. A week with a closure or a one-off
event in it is named, not silently averaged in.

**3. Par only.** No forecast, no recipes, no movements: order back up to par
and say that demand was not estimated.

**Events** are added on top, only with a confirmed headcount: headcount × the
event menu's recipe quantities × waste factor, or the quantities the event
offer itself states. The extra quantity is its own line, so it can be dropped
if the event moves. An unconfirmed event is listed, not added, with what it
would add.

### The forecast is used as given

- **The point value**, never the top of the range. The range is shown so the
  manager can choose a different number, recorded as theirs.
- **No hidden multipliers.** Weather, a holiday or a match nearby are context,
  never applied a second time.
- **Closed days** come from opening hours in setup. A day with no forecast
  uses method 2 for that day, labelled.
- **A stale forecast** (computed before a big booking) is named, and the booking
  is added as an event, not by raising the forecast.

## Expiring stock

Batches from `list_expiring_stock` that expire inside the window count as
usable stock and are flagged *"nejdřív spotřebovat: smetana 6 l, expirace 21.
12."*. They raise the order only when the manager says they will be written
off, and then by exactly that quantity.

## Figures block lines

Per order line: demand (method, inputs, days), par, usable stock with its count
date, on order with its source order, need, pack, order, leftover. Supplier
totals (lines, packs, expected cost bez DPH from the last prices paid) appear
only in the internal block.
