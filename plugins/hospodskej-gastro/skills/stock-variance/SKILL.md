---
name: stock-variance
description: "Compares counted stock with theoretical stock (opening count + purchases − POS sales through recipes − write-offs and transfers) item by item, values each difference twice, at POS sale prices as Hospodskej's zrcadlo does and separately at cost, and decomposes every significant item into ranked concrete causes, each with evidence for and against and the cheapest check. It checks structure before any loss figure, because most variance is not loss: the count window against the sales window, POS products sold without a recipe, and units that do not convert. Theft is never a stated cause and no person is named; a variance concentrated in certain shifts goes to the manager to review in person. It is read-only: fixes are handed over as what to change in the Hospodskej app, such as a recipe link, a portion size or an invoice to enter. Use when someone says \"proč nesedí sklad\", \"vyhodnoť inventuru\", \"kam mizí pivo\", \"rozdíl na zrcadle\", \"why is stock short\" or \"explain the inventory variance\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_stock_counts, get_stock_count, list_stock_movements, list_stock_items, list_recipes, get_recipe, list_invoices, analyze_write_offs and analyze_stock_health. The connector returns full inventories, not zrcadlo sheets: a zrcadlo comes as the sheet's photo or export. Without the connector it works from the count sheet, a POS item-sales export, the recipe list and the invoices the user gives, and says which part of theoretical stock it could not build."
---

# Stock Variance

A manko is far more often structural than a loss: a cocktail without a recipe,
a count in the wrong unit, an invoice never entered. This skill checks the
structure first, then compares theoretical with counted stock per item and ranks
the causes.

**Quick start**

```
→ Which count, its window aligned with the sales window; structure first
→ Theoretical vs counted in code; valued twice, never summed
→ Significant items: ranked causes; fixes handed over, record saved
```

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup": storage locations, how the venue counts, measured keg yields, zrcadlo
tolerance.

| Input | Source |
|---|---|
| Full inventories | `list_stock_counts`, `get_stock_count` (book vs counted per line) |
| Zrcadlo or own count | The sheet the user gives (photo, PDF, XLSX) |
| Movements in the window | `list_stock_movements` |
| Items, units, structural health | `list_stock_items`, `analyze_stock_health` |
| Recipes and POS links, write-offs | `list_recipes`, `get_recipe`, `analyze_write_offs`; the user's lists |
| Invoices received | `list_invoices`; `invoice-record` from `invoice-intake`; invoice PDFs |
| POS item sales | POS deductions in the movement list, else a POS item export |

## Workflow

### Step 1 — Identify the count and its opening

**Measure from the previous physical count of each item, never from book
stock.** The lines of a full inventura (`kind` full) carry the book quantity at
the moment each was counted. An item with no earlier count is *"výchozí stav"*:
no variance yet.

### Step 2 — Align the windows

**Count window and sales window must be the same, per item**: from its previous
count to this one. If the POS has not synced up to the count, or it was taken
mid-service, offer two choices (`../../shared/absent-is-not-zero.md`):
*"Pokladna je načtená do 21:14, bar se počítal ve 22:30. Prodeje za 76 minut
chybí a vyšly by jako manko. Zúžit na 21:14, nebo počkat?"*

### Step 3 — Structure before any figure

**A structural fault is accounted for before any loss figure.** Where its
size can be computed (units sold × the portion the recipe should take), it is
the item's first confirmed cause; where it cannot, the item is *"nelze
vyhodnotit, dokud ..."*. Check, in this order:

1. **POS products sold without a recipe or link**, listed with units sold in
   the window.
2. **Units**: a recipe line in g against an item in ks (skipped at sale), a
   shot linked with portion 1 to a litre item, a count typed in ml on a litre
   item.
3. **Items never baselined, negative book stock, duplicate active recipes,
   a recipe whose lines deduct nothing** (`analyze_stock_health`).
4. **Two packagings on one item** (can and bottle, glass and lahvička).

### Step 4 — Compute theoretical against counted, in code

**Per item, in its base unit:** expected = opening + received (příjem,
přesun dovnitř, výroba polotovaru) − issued (odpis, přesun ven, spotřeba na
přípravu) − sold by the POS (sale deductions through recipes, including the
keg yield loss Hospodskej books beside each pour). Variance = counted −
expected; negative is manko. **Adjustments, inventory-count movements and
reversed movements are left out** (the first two would explain away the very
difference being measured); pending ones count, because the stock is gone.
Figures block per `../../shared/computed-figures.md`.

### Step 5 — Value twice, never summed

**Sale price with VAT** in Hospodskej's zrcadlo order: the manual sale price,
what the till actually took per unit in the window, the button price divided by
its portion, the price through a recipe's output. **Cost without VAT**: batch,
then average, then last purchase price. Either can be missing: the quantity
stays, the money is *"nelze ocenit"*. Manko and přebytek are totalled separately
on each basis.
*"Manko 2 140 Kč v prodejních cenách s DPH (v nákupních cenách bez DPH
610 Kč, odhad), přebytek 380 Kč v prodejních cenách."*

### Step 6 — Pick the significant items

An item is significant when it exceeds **both** the percentage and the
koruna tolerance (the venue's zrcadlo tolerance, else Hospodskej's default
2 % and 50 Kč), or when it was off in at least 3 of its last 5 counts. A line
10x off its expected quantity is a count to recheck, reported on its own line,
never the top "loss".

### Step 7 — Decompose each significant item

**Each item gets ranked candidate causes from `reference/variance-causes.md`,
each with evidence for, evidence against and the cheapest check.** Read
the direction and its pattern over several counts first. Draught beer and
spirits follow `reference/kegs-and-yield.md`.
*"Gin Beefeater −0,62 l (−1 008 Kč v prodejních cenách). 1) Koktejl Gin Tonic
Special bez receptury: pokladna ho prodala 14×, ze skladu nic, to je 0,56 l.
Proti: nic. Ověření: Sklad → receptury. 2) Nalévání nad 4 cl: kandidát na
zbylých 0,06 l. Ověření: odměrka na jednu směnu."*

### Step 8 — Concentration, never a person

**A variance is located by count window, station or shift, never by person**,
and theft is never stated as a cause:
*"Manko se opakuje v zrcadlech po nedělních směnách (3 ze 4). Doporučuji, aby
to manažer prošel osobně."* Then stop.

### Step 9 — Hand over the fixes

**Read-only.** Each fix says what to change in the Hospodskej app and what it
does to the variance: a recipe link, a shot's portion on the item's POS link, a
can split off a shared bottle item, a missing invoice, staff meals recorded as
write-offs with a note. A wrong opening on a zrcadlo is corrected by the manager
on the sheet; an approved inventura only by a new movement.

## Approval gates

Per `../../shared/approval-gates.md`. Saving a unit conversion or a
product-to-item mapping into the venue setup needs a yes after the user saw it
with examples. A note to staff about counting is drafted only on request; the
manager sends it.

## Output

Per `../../shared/replies.md`: the headline (items in agreement out of
counted, manko and přebytek on both bases), structural findings first, then a
table of at most 12 items (Položka | Rozdíl | V prodejních cenách | V nákupních
cenách | Nejpravděpodobnější příčina | Ověření), then *"Co změnit v aplikaci
Hospodskej"*. The page `report-output/sklad-rozdil-<venue_id>-<YYYY-MM-DD>.html`
follows `../../shared/artifact-style.md`. The `stock-variance-record` goes to
`report-output/records/stock-variance-<venue_id>-<YYYY-MM-DD>.json`.

## Edge cases and failure modes

- **Two counts of one item on one day**: read as one, the later count wins,
  both shown.
- **Counted in the wrong place**: ask which locations (cellar, bar) the sheet
  covers.
- **Variance with no sales data at all**: the count is reported, the
  variance is not.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Count sheet, POS item export, recipes, invoices; every missing part named with the items it leaves unmeasured |
| Zrcadlo sheet (connector only) | Full inventories only; *"zrcadla konektor nevrací, pošlete list"* |
| Recipes | Only directly linked items are measured |

## Chain position

No chain runs it. Its `stock-variance-record` is read by `morning-report`
(exception lines) and by `root-cause`, when a variance becomes an incident.

## Reference files

- `reference/variance-causes.md`: Step 7, always, before naming any cause.
- `reference/kegs-and-yield.md`: Steps 4 and 7, for draught beer, wine and
  spirits.
- `../../shared/contracts/stock-variance-record.md`: when saving the record.
