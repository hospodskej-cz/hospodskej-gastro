# Yields and losses

## Where a yield may come from

**A yield is a fact about this kitchen, not about kitchens.**

| Source | Basis |
|---|---|
| The recipe itself (`waste_factor`, `output_quantity`) | `assumed`, unless the recipe says it was weighed |
| The venue's own measurement (a weigh test in setup) | `measured` |
| The user, in this run | `assumed`, or `measured` if they say they weighed it |

**Never**: a cookbook table, a supplier's spec sheet, "obvykle", or a figure
the skill remembers. Without a source, the loss is not applied and the line
says so: *"ztráta při tepelné úpravě neuvedena: porce nejde ověřit"*.

## Gross, net, and which one the recipe gives

Settle this per line first, because the price is always per unit **bought**.

- **Gross (brutto)**: as bought, before cleaning. Hospodskej recipe lines are
  normally written this way, with `waste_factor` as the extra bought.
  Cost = quantity × waste factor × price.
- **Net (netto)**: cleaned, or cooked, or plated. A recipe card that says
  "150 g masa na porci" usually means cooked or trimmed meat. Gross = net ÷
  (trim yield × cooking yield), and the price applies to the gross.

When a card does not say which, ask once: *"150 g hovězího na porci: syrové,
nebo hotové?"*

## The stages

Trim / cleaning (čištění), cooking (tepelná úprava), portioning (porcování:
end cuts, the last portion in the gastronorm), and anything else the venue
names, such as keg losses.

Stages multiply: 2,000 kg bought × 0,92 trim × 0,65 cooking = 1,196 kg
cooked. Each factor is listed with its source.

## Hospodskej's waste factor

`waste_factor` on a Hospodskej recipe line is a **multiplier, not a
percentage**: 1,05 means 5 % more is bought than the recipe line says, and it
is what the POS deduction uses. Record it verbatim, list it once in `losses`
as the same fact (yield factor = 1 ÷ 1,05), and **never apply a second loss
for the same stage on top of it**. If the venue's measurement disagrees with
it, show both and say which priced the line; changing the recipe is the
manager's step in the app.

## Batch yield and portions

`portions_per_batch` comes from the recipe's output quantity or the user, and
may be fractional (2,5 l of sauce at 0,2 l is 12,5 portions); never round it.
A portion size that differs from what the kitchen plates is a question for the
chef, never corrected silently.

## Drinks

- **Bottled drinks and spirits**: the unit conversion is on the stock card or
  invoice (0,7 l bottle, 0,04 l pour); no loss unless the venue measured one.
- **Draught beer**: a keg never yields 100 %. Only the venue's measured yield
  (from setup) or the user's figure is used. Without one, the cost is labelled
  *"bez výtěžnosti sudu: spodní hranice nákladu"*.
- **Cocktails**: each component is a line; ice, garnish and syrups made in
  house are semi-finished items or optional lines.

## Saving a measured yield

A weigh test the user reports is saved to the setup **only as a saved rule
with a yes**: the item, the stage, gross and net weights, the date and who
weighed it, shown first with what it changes (*"guláš by stál o 3,10 Kč na
porci víc"*). Until then it prices this run only.
