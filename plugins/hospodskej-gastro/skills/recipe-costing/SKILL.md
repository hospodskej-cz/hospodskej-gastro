---
name: recipe-costing
description: "Costs one portion of a dish or drink, line by line, at the prices the venue actually paid: the latest named invoice with its date, else the stock item's average cost (labelled), else a labelled placeholder that blocks a firm price. Applies yields and losses (gross to net weight, cleaning and trim, cooking, portioning) only from the recipe, the venue's measured data or the user, each tagged measured or assumed, and never invents one. Shows each line's price source, then food or beverage cost % against the venue's target and a suggested price: cost divided by the target, VAT from the product's own source, the venue's rounding rule, and contribution margin in Kč. The price is suggested, never set; the result is saved as a recipe-cost record for event offers and menu engineering. Use when someone says \"spočítej recepturu\", \"kolik nás stojí guláš\", \"jakou cenu dát\", \"vydělává ten burger?\", \"zdražilo maso, co s cenou\", \"cost this recipe\", \"what should we charge for this dish\"."
compatibility: "Requires none. Reads the Hospodskej connector where live: get_recipe and list_recipes (lines, yields, waste_factor, linked stock items), list_invoices and get_invoice (prices actually paid), get_stock_item (average cost, base unit, allergens), estimate_recipe_cost (cross-check only; it prices at stock average, then last purchase price). Without the connector it reads invoice-record data from invoice-intake, or a recipe card and invoices the user provides, labelling every line's source. Product VAT and current selling prices come from a POS export or the user."
---

# Recipe Costing

A dish priced in spring and never re-costed after beef rose a fifth still
looks fine on the menu; the margin just quietly left. Recipe costing is the
check that catches it, and it fails in predictable ways when done by eye:
costing at a stock average that still carries last summer's cheap delivery;
costing 150 g of plated goulash as if 150 g were bought, when 2 kg of kližka
bought gives far less on the plate; a "food cost 28 %" from a recipe with three
lines missing a price, reported as if complete; VAT taken from memory, or
added twice.

This skill costs at **what the venue actually paid**, with every loss from a
named source, and says plainly how firm the result is. It suggests a price; it
never sets one. The manager changes prices in the POS and recipes in the
Hospodskej app.

**Quick start**

```
→ Load the recipe: lines, quantities, units, waste_factor, batch yield, portions
→ Price each line: latest named invoice → stock average (labelled) → placeholder (labelled, blocks firm)
→ Units converted only where the stock card or the invoice states it
→ Yields and losses from the recipe, measured data or the user, tagged measured / assumed. Never invented
→ Cost per portion in code. A missing line makes it incomplete, never 0
→ Cost % against the target; suggested price = cost ÷ target, then VAT from the product, then rounding
→ Contribution margin in Kč. The price is suggested, never set
→ Save the recipe-cost record
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: measured yields (weigh tests), the rounding rule, targets
confirmed there, and the POS in use.

| Input | Source | Form |
|---|---|---|
| Recipe: lines, quantities, units, `waste_factor`, batch yield, portions | `get_recipe` / `list_recipes`, a recipe card, or typed | Connector, file |
| Prices actually paid | `list_invoices` / `get_invoice` over a stated window, or `../../shared/contracts/invoice-record.md` | Connector, contract |
| Stock average cost, base unit, allergens | `get_stock_item` | Connector |
| Measured yields and losses | Venue setup, or the user | Config |
| Target food / beverage cost % | `GASTRO_TARGET_FOOD_COST_PCT`, `GASTRO_TARGET_BEVERAGE_COST_PCT`, else setup | Env, config |
| Rounding | `GASTRO_MARGIN_RULES.rounding`, else setup | Env, config |
| Product VAT rate and current price | POS product export, or the user | File |
| A supplier's bid, on request only | `supplier-sourcing` | `../../shared/contracts/supplier-bid.md` |

## Workflow

### Step 1 — Load the recipe

**Cost the recipe the POS actually deducts**: in Hospodskej, the newest active
recipe linked to the product, with its `waste_factor` and unit conversion. A
draft or an older version is named if that is what was asked. Record the kind
(`sale`, or `semi_finished` for a polotovar), and whether it is food or
beverage; an unclear category stays `unclassified` and gets no target until
the user says.

**A semi-finished component is costed first, as its own record**: the
house demi-glace, the dumpling made in-house. Its cost per unit then prices
the dish. Never price a polotovar from a selling price.

### Step 2 — Price each line at what was paid

**The price actually paid on the latest named invoice, with its date, net of
VAT.** Search a stated window (say which: *"faktury 1. 9.-19. 12."*). Apply
line discounts and any credit note (dobropis) against that line; leave
packaging deposits (zálohy na obaly) out, they are not cost. Show the
invoice number, supplier and date, and flag a price older than 90 days.

**Else the stock item's average cost, labelled** *"průměrná skladová cena, ne
faktura"*. It lags a price rise, which is why it is second.

**Else a placeholder the user gives, labelled** `[CENA ODHADEM]`, which makes
the record `firm: false`: no firm price and no firm suggestion rests on it.

**Else the line is missing**: cost unknown, never 0.

`estimate_recipe_cost` runs as a cross-check, quoted as that tool's figure.
It prices at the stock average, then the last purchase price, so a gap
between it and the invoice-priced cost usually means prices are moving:
*"Podle estimate_recipe_cost 66,40 Kč, podle faktur 70,19 Kč: hovězí na
poslední faktuře dražší než skladový průměr."*

### Step 3 — Units

**A conversion is used only where the stock card or the invoice states it.**
g to kg and ml to l are arithmetic; *karton 6 × 1 l* to litres needs the
line to say so; *ks* to kg needs a stated piece weight. Otherwise the line is
unpriced: *"jednotka nesedí: receptura v g, sklad v ks, převod neuveden"*.

### Step 4 — Yields and losses

**Every loss has a source and a basis**: the recipe (including Hospodskej's
`waste_factor`, a multiplier applied once), the venue's own weighing
(`measured`), or the user (`assumed` unless they weighed it). Gross versus net
is settled per line before any price is applied. No yield from a cookbook, a
supplier sheet or "usually". Read `reference/yields-and-losses.md`.

### Step 5 — Compute the cost per portion

**In code, then quoted** (`../../shared/computed-figures.md`), with a figures
block. The reply shows each line's source:

*"Guláš s knedlíkem: 70,19 Kč bez DPH na porci. Hovězí kližka 289,00 Kč/kg
z faktury FV-2026-1187 (Masna Novák, 11. 12.), cibule průměrná skladová cena
18,40 Kč/kg (faktura za 1. 9.-19. 12. nenalezena), knedlík 48 Kč/kg odhadem od
vás, takže cena není pevná. Naceněno 5 z 5 řádků, 1 odhadem."*

A missing line leaves `cost_per_portion_net` empty; the priced lines are shown
as a labelled partial figure with "4 z 5", never scaled up.

### Step 6 — Cost % and a suggested price

**Suggested price = cost per portion ÷ target, then VAT from the product's own
source, then the venue's rounding rule.** Contribution margin in Kč bez DPH at
the current and the suggested price. Read `reference/pricing.md`.

*"Při současné ceně 219 Kč food cost 35,9 % proti cíli 30 %. Navrhovaná cena
269 Kč s DPH (sazba podle produktu v pokladně, zaokrouhleno na devítku),
příspěvek na porci by vzrostl ze 125,35 na 169,99 Kč bez DPH. Orientačně:
knedlík je odhadem. Cenu měníte vy v pokladně."*

**Theoretical is not actual.** Hospodskej's food cost card is actual
(approved invoices for the month against net revenue, split into Jídlo and
Pití, with "nezařazeno" for what it cannot classify). A recipe cost is
theoretical. A gap between the two is a finding for `stock-variance`, not a
correction to either.

### Step 7 — Save the record and hand over changes

**Save the recipe-cost record** per `../../shared/contracts/recipe-cost.md`,
`approval_state: draft`. If the costing shows the recipe itself is wrong (a
line in g against a stock item in ks, a waste factor of 1,5 nobody can
explain), say exactly what to change and where, in the recipe editor in the
Hospodskej app; the connector changes nothing.

## Approval gates

Per `../../shared/approval-gates.md`. Computing and saving the record need no
yes; the record stays `draft` until the manager accepts its yields and
placeholders (ask who). **Saving a measured yield or a unit conversion to the
setup is a saved rule**: shown with an example, saved only after a yes.
**No price is set and no recipe is changed by this skill.**

## Output

Per `../../shared/replies.md`: the headline cost per portion with firmness;
a table of at most 12 lines (ingredient, quantity, loss, price, basis, source,
line cost), the rest in the file; totals; the pricing block. Saved:
`kalkulace-receptury-<recipe>-<YYYY-MM-DD>.xlsx` with the figures block, and
the record as `naklady-receptur/<record_key>.recipe-cost.yaml`.

## Edge cases and failure modes

- **Two suppliers, two prices**: the latest named invoice prices the line; the
  other is shown beside it.
- **A one-off price spike** (tomatoes in January): the latest invoice still
  rules; show the stock average beside it so the spike is visible.
- **Invoice in EUR or a price s DPH**: flagged, never converted silently.
- **A recipe yielding 2,5 l of sauce at 0,2 l a portion**: 12,5 portions, not
  rounded.
- **Draught beer**: the keg yield only from the venue's measurement in setup
  or the user; without it the cost is labelled *"bez výtěžnosti sudu: spodní
  hranice nákladu"*.
- **A semi-finished item that contains itself** (a circular recipe): stop and
  name the loop.
- **Allergens**: the union from stock cards; any line with unknown allergens
  makes `allergens_complete: false`, and the dish is never called "bez
  alergenů".
- **Staff meals and tastings** are write-offs, not recipe cost.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Recipe from a card or typed; prices from invoice-record data or invoices the user gives |
| Invoices for an ingredient | Stock average, labelled; else placeholder or missing |
| Stock cards | No average cost, no allergens: `allergens_complete: false` |
| Target % | Cost and contribution margin only; no suggested price, the variable named |
| Product VAT source | Net suggestion only; gross blocked, *"sazba DPH neuvedena"* |
| Rounding rule | Unrounded, the missing rule named |
| Code execution | *"Spočítáno čtením, ne výpočtem — ověřte."*, figures block kept |

## Chain position

**Chain 1, `event-inquiry-to-quote`**, costs the proposed menu before G3.
Standalone for any dish. Produces **recipe-cost** records for `event-quote`
and `menu-engineering`; consumes invoice-record and, on request only,
supplier-bid.

## Reference files

| File | Load when |
|---|---|
| `reference/yields-and-losses.md` | Step 4: always, before any loss is applied |
| `reference/pricing.md` | Step 6: targets, VAT, rounding, contribution margin |
| `../../shared/contracts/recipe-cost.md` | Step 7: the record's shape and `firm` |
| `../../shared/absent-is-not-zero.md` | Steps 2 and 3: a missing price or conversion is never 0 |
| `../../shared/computed-figures.md` | Step 5: the figures block |
