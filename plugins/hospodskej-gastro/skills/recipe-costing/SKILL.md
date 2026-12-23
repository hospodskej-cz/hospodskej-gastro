---
name: recipe-costing
description: "Costs one portion of a dish or drink, line by line, at the prices the venue actually paid: the latest named invoice with its date, else the stock item's average cost (labelled), else a labelled placeholder that blocks a firm price. Applies yields and losses (gross to net weight, cleaning and trim, cooking, portioning) only from the recipe, the venue's measured data or the user, each tagged measured or assumed, and never invents one. Shows each line's price source, then food or beverage cost % against the venue's target and a suggested price: cost divided by the target, VAT from the product's own source, the venue's rounding rule, and contribution margin in Kč. The price is suggested, never set; the result is saved as a recipe-cost record for event offers and menu engineering. Use when someone says \"spočítej recepturu\", \"kolik nás stojí guláš\", \"jakou cenu dát\", \"vydělává ten burger?\", \"zdražilo maso, co s cenou\", \"cost this recipe\", \"what should we charge for this dish\"."
compatibility: "Requires none. Reads the Hospodskej connector where live: get_recipe and list_recipes (lines, yields, waste_factor, linked stock items), list_invoices and get_invoice (prices actually paid), get_stock_item (average cost, base unit, allergens), estimate_recipe_cost (cross-check only; it prices at stock average, then last purchase price). Without the connector it reads invoice-record data from invoice-intake, or a recipe card and invoices the user provides, labelling every line's source. Product VAT and current selling prices come from a POS export or the user."
---

# Recipe Costing

Costs one portion at **what the venue actually paid**, with every loss from a
named source, and says how firm the result is. It suggests a price; it never
sets one. The manager changes prices in the POS and recipes in the Hospodskej
app.

**Quick start**

```
→ Price each line: latest named invoice → stock average (labelled) → placeholder (blocks firm)
→ Conversions, yields and losses only from a source. A missing line is never 0
→ Suggested price = cost ÷ target, then VAT from the product, then rounding
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: measured yields (weigh tests), the rounding rule, targets
confirmed there, and the POS in use.

| Input | Source |
|---|---|
| Recipe: lines, quantities, units, `waste_factor`, batch yield, portions | `get_recipe` / `list_recipes`, a recipe card, or typed |
| Prices actually paid | `list_invoices` / `get_invoice` over a stated window, or `../../shared/contracts/invoice-record.md` |
| Stock average cost, base unit, allergens | `get_stock_item` |
| Target food / beverage cost %, rounding | `target_food_cost_pct`, `target_beverage_cost_pct`, `margin_rules.rounding`, else setup |
| Product VAT rate and current price | POS product export, or the user |
| A supplier's bid, on request only | `supplier-sourcing`, `../../shared/contracts/supplier-bid.md` |

## Workflow

### Step 1 — Load the recipe

**Cost the recipe the POS actually deducts**: in Hospodskej, the newest active
recipe linked to the product, with its `waste_factor` and unit conversion. A
draft or an older version is named if that is what was asked. Record the kind
(`sale`, or `semi_finished` for a polotovar), and whether it is food or
beverage; an unclear category stays `unclassified` and gets no target until
the user says.

**A semi-finished component is costed first, as its own record**, and its cost
per unit then prices the dish, never a selling price.

### Step 2 — Price each line at what was paid

1. **The price actually paid on the latest named invoice, with its date, net
   of VAT.** Search a stated window (say which: *"faktury 1. 9.-19. 12."*).
   Apply line discounts and any credit note (dobropis) against that line;
   leave packaging deposits (zálohy na obaly) out. Show the invoice number,
   supplier and date, and flag a price older than 90 days.
2. **Else the stock item's average cost, labelled** *"průměrná skladová cena,
   ne faktura"*. It lags a price rise.
3. **Else a placeholder the user gives, labelled** `[CENA ODHADEM]`, which
   makes the record `firm: false`.
4. **Else the line is missing**: cost unknown, never 0.

`estimate_recipe_cost` runs as a cross-check, quoted as that tool's figure.
It prices at the stock average, then the last purchase price, so a gap
usually means prices are moving: *"Podle estimate_recipe_cost 66,40 Kč, podle
faktur 70,19 Kč: hovězí na poslední faktuře dražší než skladový průměr."*

### Step 3 — Units

**A conversion is used only where the stock card or the invoice states it.**
g to kg and ml to l are arithmetic; *karton 6 × 1 l* to litres needs the
line to say so; *ks* to kg needs a stated piece weight. Otherwise the line is
unpriced: *"jednotka nesedí: receptura v g, sklad v ks, převod neuveden"*.

### Step 4 — Yields and losses

**Every loss has a source and a basis**, and gross versus net is settled per
line before any price is applied. Read `reference/yields-and-losses.md` first.

### Step 5 — Compute the cost per portion

**In code, then quoted** (`../../shared/computed-figures.md`), each line with
its source:

*"Guláš s knedlíkem: 70,19 Kč bez DPH na porci. Hovězí kližka 289,00 Kč/kg
z faktury FV-2026-1187 (Masna Novák, 11. 12.), cibule průměrná skladová cena
18,40 Kč/kg (faktura za 1. 9.-19. 12. nenalezena), knedlík 48 Kč/kg odhadem od
vás, takže cena není pevná. Naceněno 5 z 5 řádků, 1 odhadem."*

A missing line leaves `cost_per_portion_net` empty; the priced lines are shown
as a labelled partial figure with "4 z 5", never scaled up.

### Step 6 — Cost % and a suggested price

**Suggested price = cost per portion ÷ target, then VAT from the product's own
source, then the venue's rounding rule**, with the contribution margin in Kč.
Read `reference/pricing.md`.

*"Při současné ceně 219 Kč food cost 35,9 % proti cíli 30 %. Navrhovaná cena
269 Kč s DPH (sazba podle produktu v pokladně, zaokrouhleno na devítku),
příspěvek na porci by vzrostl ze 125,35 na 169,99 Kč bez DPH. Orientačně:
knedlík je odhadem. Cenu měníte vy v pokladně."*

**Theoretical is not actual.** Hospodskej's food cost card is actual
(approved invoices for the month against net revenue); a recipe cost is
theoretical. A gap between the two is a finding for `stock-variance`, not a
correction to either.

### Step 7 — Save the record and hand over changes

**Save the recipe-cost record** per `../../shared/contracts/recipe-cost.md`.
If the costing shows the recipe itself is wrong (a line in g against a stock
item in ks, a waste factor of 1,5 nobody can explain), say exactly what to
change in the recipe editor in the Hospodskej app.

## Approval gates

Per `../../shared/approval-gates.md`. Computing and saving the record need no
yes; the record stays `draft` until the manager accepts its yields and
placeholders (ask who). **Saving a measured yield or a unit conversion to the
setup is a saved rule**: shown with an example, saved only after a yes.

## Output

Per `../../shared/replies.md`: the headline cost per portion with firmness;
a table of at most 12 lines (ingredient, quantity, loss, price, basis, source,
line cost), the rest in the file; totals; the pricing block. Saved:
`kalkulace-receptury-<recipe>-<YYYY-MM-DD>.xlsx` with the figures block, and
the record as `naklady-receptur/<record_key>.recipe-cost.yaml`.

## Edge cases and failure modes

- **Two suppliers, two prices**, or **a one-off price spike**: the latest named
  invoice prices the line; the other price, or the stock average, is shown
  beside it.
- **Invoice in EUR or a price s DPH**: flagged, never converted silently.
- **A semi-finished item that contains itself** (a circular recipe): stop and
  name the loop.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Recipe from a card or typed; prices from invoice-record data or invoices the user gives |
| Stock cards | No average cost, no allergens: `allergens_complete: false` |
| Target % | Cost and contribution margin only; no suggested price, the rate key named |

## Chain position

**Chain 1, `event-inquiry-to-quote`**, costs the proposed menu before G3;
standalone for any dish. Produces **recipe-cost** records for `event-quote`
and `menu-engineering`.

## Reference files

- `reference/yields-and-losses.md`: Step 4, always, before any loss is applied
- `reference/pricing.md`: Step 6
- `../../shared/contracts/recipe-cost.md`: Step 7
