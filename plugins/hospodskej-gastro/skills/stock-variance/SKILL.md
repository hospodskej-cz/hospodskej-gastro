---
name: stock-variance
description: "Compares counted stock with theoretical stock (opening count + purchases − POS sales through recipes − write-offs and transfers) item by item, values each difference twice, at POS sale prices as Hospodskej's zrcadlo does and separately at cost, and decomposes every significant item into ranked concrete causes, each with evidence for and against and the cheapest check. It checks structure before any loss figure, because most variance is not loss: the count window against the sales window, POS products sold without a recipe, and units that do not convert. Theft is never a stated cause and no person is named; a variance concentrated in certain shifts goes to the manager to review in person. It is read-only: fixes are handed over as what to change in the Hospodskej app, such as a recipe link, a portion size or an invoice to enter. Use when someone says \"proč nesedí sklad\", \"vyhodnoť inventuru\", \"kam mizí pivo\", \"rozdíl na zrcadle\", \"why is stock short\" or \"explain the inventory variance\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_stock_counts, get_stock_count, list_stock_movements, list_stock_items, list_recipes, get_recipe, list_invoices, analyze_write_offs and analyze_stock_health. The connector returns full inventories, not zrcadlo sheets: a zrcadlo comes as the sheet's photo or export. Without the connector it works from the count sheet, a POS item-sales export, the recipe list and the invoices the user gives, and says which part of theoretical stock it could not build."
---

# Stock Variance

"Manko 3 800 Kč na baru" usually ends in one conclusion: somebody drinks.
In real Czech venues the cause is far more often structural. A cocktail went
on the menu without a recipe, so the POS sold rum and deducted nothing. A
0,2 l can and a 0,75 l bottle sit on one stock item and the count swings both
ways. A count was typed in millilitres on a litre item. An invoice was never
entered. The keg's yield was assumed to be 100 %. Blaming the bar for any of
these damages a team and fixes nothing.

This skill checks the structure first, then computes theoretical against
counted per item, values the difference twice and decomposes each significant
item into ranked causes. Hospodskej values its zrcadlo **at the sale price
including VAT**, because a missing bottle cost the venue a lost sale; the cost
figure is shown beside it, labelled, and the two are never added.

**Quick start**

```
→ Venue setup; which count (inventura, zrcadlo, own sheet) and its window
→ Align the count window with the sales window, or stop and say why
→ Structure first: products without recipes, units, never-baselined items, mixed packaging
→ Theoretical vs counted per item, in code, in the item's base unit
→ Value twice: sale price with VAT (zrcadlo rule) and cost without VAT, never summed
→ Significant items: over both tolerances, recurring, or 10x off (a count to recheck)
→ Each significant item: ranked causes with evidence for / against and the cheapest check
→ Concentration by count window or shift only; theft is never a cause
→ Fixes handed over as what to change in the Hospodskej app
→ Page + stock-variance-record saved; reply leads with structure, then items
```

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup": storage locations (bar, kitchen, cellar, cold room), how and when the
venue counts, measured keg yields, and any zrcadlo tolerance.

| Input | Source | Form |
|---|---|---|
| Full inventories | `list_stock_counts`, `get_stock_count` (book vs counted per line) | Connector |
| Zrcadlo or own count | The sheet the user gives | Photo, PDF, XLSX |
| Movements in the window | `list_stock_movements` (receive, consume, waste, transfer, prep output, adjustment, inventory count) | Connector |
| Items and units | `list_stock_items` | Connector |
| Recipes and POS links | `list_recipes`, `get_recipe` | Connector; recipe list |
| Invoices received | `list_invoices` | Connector; invoice PDFs |
| Write-offs | `analyze_write_offs` | Connector; write-off list |
| Structural health | `analyze_stock_health` (negative stock, unit mismatches, items without a baseline) | Connector |
| POS item sales | POS deductions in the movement list, else a POS item export | Connector; CSV / XLSX |
| Invoice records | `invoice-record` from `invoice-intake`, if it ran | `../../shared/contracts/invoice-record.md` |

## Workflow

### Step 1 — Identify the count and its opening

**Measure from the previous physical count of each item, never from book
stock.** A full inventura (`kind` full) sets book stock to the count when the
manager approves it; its lines carry the book quantity at the moment each line
was counted. A zrcadlo is a spot count at a bar handover, measured against the
item's previous count plus the movements since. Book stock that was never
baselined is useless as a basis (Hospodskej met a draught beer at −54 831 l).
An item with no earlier count is *"výchozí stav"*: no variance yet.

### Step 2 — Align the windows

**Count window and sales window must be the same, per item.** The window runs
from the previous count of the item to this one. If the POS has not synced up
to the count time, or the count was taken mid-service, the sales are
incomplete: offer two choices, narrow to the overlap or wait and re-run
(`../../shared/absent-is-not-zero.md`).
*"Pokladna je načtená do 21:14, bar se počítal ve 22:30. Prodeje za 76 minut
chybí a vyšly by jako manko. Zúžit na 21:14, nebo počkat?"*

### Step 3 — Structure before any figure

**A structural fault is accounted for before any loss figure.** Where its
size can be computed (units sold × the portion the recipe should take), it is
the item's first confirmed cause; where it cannot, the item is *"nelze
vyhodnotit, dokud ..."*. Check, in this order:

1. **POS products sold without a recipe or link** (the most common cause):
   they deducted nothing. List them with units sold in the window.
2. **Units**: a recipe line in g against an item in ks (skipped at sale), a
   shot linked with portion 1 to a litre item (a whole litre per shot), a
   count typed in ml on a litre item.
3. **Items never baselined, negative book stock, duplicate active recipes,
   a recipe whose lines deduct nothing** (`analyze_stock_health`).
4. **Two packagings on one item** (can and bottle, glass and lahvička).

*"Pokladna a sklad se shodnou u 41 ze 47 položek. Šest koktejlů zavedených
1. 12. nemá recepturu, takže se za ně neodepsal rum, gin ani Aperol. U ginu
to vysvětluje 0,56 l z manka 0,62 l; rum a Aperol nevyhodnocuji, dokud
nebudou receptury, porci neznám."*

### Step 4 — Compute theoretical against counted, in code

**Per item, in its base unit:** expected = opening + received (příjem,
přesun dovnitř, výroba polotovaru) − issued (odpis, přesun ven, spotřeba na
přípravu) − sold by the POS (sale deductions through recipes, including the
keg yield loss Hospodskej books beside each pour). Variance = counted −
expected; negative is manko. **Adjustments and inventory-count movements are
left out**: they exist to make the book agree and would explain away the
very difference being measured. Reversed movements are left out; pending ones
count, because the stock is gone. Figures block per
`../../shared/computed-figures.md`.

### Step 5 — Value twice, never summed

**Sale price with VAT** follows Hospodskej's zrcadlo order: the manager's
manual sale price, then what the till actually took per unit in the window,
then the button price divided by its portion, then the price through a
recipe's output. **Cost without VAT**: batch cost, then average, then last
purchase price. Either can be missing: the quantity stays, the money is
*"nelze ocenit"*. Manko and přebytek are totalled separately on each basis.
*"Manko 2 140 Kč v prodejních cenách s DPH (v nákupních cenách bez DPH
610 Kč, odhad), přebytek 380 Kč v prodejních cenách."*

### Step 6 — Pick the significant items

An item is significant when it exceeds **both** the percentage and the
koruna tolerance (the venue's zrcadlo tolerance, else Hospodskej's default
2 % and 50 Kč), or when it was off in at least 3 of its last 5 counts, a small
steady leak being exactly what a recurring check should find. A line 10x off
its expected quantity is a count to recheck, reported on its own line, never
the top "loss".

### Step 7 — Decompose each significant item

**Each item gets ranked candidate causes from `reference/variance-causes.md`,
each with evidence for, evidence against and the cheapest check.** Read the
shape first: raw manko beside an equal polotovar přebytek is prep cooked
without a record; a swing in both directions over several counts is mixed
packaging or inconsistent counting; a steady přebytek points at recipes that
overstate or a delivery never entered; a steady manko at a missing recipe,
over-portioning or unrecorded staff meals. Draught beer and spirits follow
`reference/kegs-and-yield.md`.
*"Gin Beefeater −0,62 l (−1 008 Kč v prodejních cenách). 1) Koktejl Gin Tonic
Special bez receptury: pokladna ho prodala 14×, ze skladu nic, to je 0,56 l.
Proti: nic. Ověření: Sklad → receptury. 2) Nalévání nad 4 cl: kandidát na
zbylých 0,06 l. Ověření: odměrka na jednu směnu."*

### Step 8 — Concentration, never a person

**A variance is located by count window, station or shift, never by
person**, and theft is never stated as a cause
(`../../shared/approval-gates.md`):
*"Manko se opakuje v zrcadlech po nedělních směnách (3 ze 4). Doporučuji, aby
to manažer prošel osobně."* Then stop.

### Step 9 — Hand over the fixes

**Read-only.** Each fix says what to change in the Hospodskej app and what it
does to the variance: link the cocktail to a recipe, set the shot's portion on
the item's POS link, split a can off the shared bottle item, enter the missing
invoice, record staff meals as write-offs with a note. A wrong opening on a
zrcadlo is corrected by the manager on the sheet; an approved inventura is
corrected only by a new movement. Nothing is applied.

## Approval gates

Nothing is written anywhere. Saving a unit conversion or a product-to-item
mapping into the venue setup needs a yes after the user saw it with examples
(`../../shared/approval-gates.md`). A note to staff about counting procedure
is drafted only on request; the manager sends it.

## Output

Per `../../shared/replies.md`: the headline (items in agreement out of
counted, manko and přebytek on both bases), structural findings first, then a
table of at most 12 items (Položka | Rozdíl | V prodejních cenách | V nákupních
cenách | Nejpravděpodobnější příčina | Ověření), then *"Co změnit v aplikaci
Hospodskej"*. The page `report-output/sklad-rozdil-<venue_id>-<YYYY-MM-DD>.html`
follows `../../shared/artifact-style.md`. The `stock-variance-record` goes to
`report-output/records/stock-variance-<venue_id>-<YYYY-MM-DD>.json`.

## Edge cases and failure modes

- **Two counts of one item on one day** (a recount after an invoice was
  entered): read as one, the later count wins, both shown.
- **Transfers between bar and kitchen**: a kitchen manko with an equal bar
  přebytek is a missing transfer, not two problems. Between venues, the
  connector sees one venue; ask for the other side.
- **Counted in the wrong place**: stock in the cellar and behind the bar
  counted once or twice. Ask which locations the sheet covers.
- **Dobropis not entered**: goods returned to the supplier look like manko.
- **Empty kegs and crates counted as stock**: packaging deposits are not
  stock (Hospodskej sets deposit lines aside).
- **Polotovar made in the kitchen**: its raw ingredients move only through a
  completed prep task; an undone task shows as manko on raw, přebytek on
  polotovar.
- **Variance with no sales data at all**: the count is reported, the
  variance is not.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Count sheet + POS item export + recipes + invoices; every missing part named with the items it leaves unmeasured |
| Zrcadlo sheet (connector only) | Full inventories only; *"zrcadla konektor nevrací, pošlete list"* |
| Recipes | POS sales cannot deduct; only directly linked items are measured |
| Sale prices | Variance in quantity and cost only |
| Cost prices | Variance in quantity and sale price only |
| Previous count | *"výchozí stav"*, no variance |
| Code execution | *"Spočítáno čtením, ne výpočtem — ověřte."*, figures block kept |

## Chain position

No chain runs it. Its `stock-variance-record` is read by `morning-report`
(exception lines) and by `root-cause`, when a variance becomes an incident.

## Reference files

| File | Load when |
|---|---|
| `reference/variance-causes.md` | Step 7, always, before naming any cause |
| `reference/kegs-and-yield.md` | Steps 4 and 7, for draught beer, wine by the glass and spirits |
| `../../shared/absent-is-not-zero.md` | Steps 2 and 3 |
| `../../shared/computed-figures.md` | Steps 4 and 5 |
| `../../shared/contracts/stock-variance-record.md` | When saving the record |
