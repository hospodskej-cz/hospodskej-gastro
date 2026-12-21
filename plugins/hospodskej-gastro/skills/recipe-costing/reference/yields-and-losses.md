# Yields and losses

**A yield is a fact about this kitchen, not about kitchens.** The same beef
shoulder loses a different share in a different cut, a different combi oven
and a different cook's hands. That is why a yield comes only from three
places and carries its basis.

## Where a yield may come from

| Source | Basis | Example |
|---|---|---|
| The recipe itself | `assumed` (unless the recipe says it was weighed) | Hospodskej `waste_factor` 1,10 on onions; `output_quantity` 10 porcí |
| The venue's own measurement | `measured` | Weigh test in setup: kližka 2,000 kg bought, 1,840 kg after trimming, 4. 11. |
| The user, in this run | `assumed`, or `measured` if they say they weighed it | "Z kila brambor po oloupání zbude asi 800 gramů" |

**Never**: a cookbook table, a supplier's spec sheet, "obvykle", or a figure
the skill remembers. Without a source, the loss is not applied and the line
says so: *"ztráta při tepelné úpravě neuvedena: porce nejde ověřit"*.

## Gross, net, and which one the recipe gives

Settle this per line before any price is applied, because the price is always
per unit **bought**.

- **Gross (brutto)**: as bought, before cleaning. Hospodskej recipe lines are
  normally written this way, with `waste_factor` as the extra bought.
  Cost = quantity × waste factor × price.
- **Net (netto)**: cleaned, or cooked, or plated. A recipe card that says
  "150 g masa na porci" usually means cooked or trimmed meat. Gross = net ÷
  (trim yield × cooking yield), and the price applies to the gross.

When a card does not say which, ask once: *"150 g hovězího na porci: syrové,
nebo hotové?"* The difference on braised beef can be a third of the cost.

## The stages

| Stage | What it is | Typical gastro case |
|---|---|---|
| Trim / cleaning (čištění) | Peel, bones, fat, outer leaves | Onions, root vegetables, whole fish, beef with sinew |
| Cooking (tepelná úprava) | Water and fat lost in the pan or combi oven | Braised and roasted meat, reduced sauces |
| Portioning (porcování) | What does not reach a plate: end cuts, the last portion in the gastronorm, cake slicing | Roasts, terrines, cakes, a pot of soup |
| Other | Anything the venue names | Draught beer: line cleaning, foam, the last litre in the keg |

Stages multiply: 2,000 kg bought × 0,92 trim × 0,65 cooking = 1,196 kg
cooked. Each factor is listed with its source; the product is computed in
code.

## Hospodskej's waste factor

`waste_factor` on a Hospodskej recipe line is a **multiplier, not a
percentage**: 1,05 means 5 % more is bought than the recipe line says, and it
is what the POS deduction uses. Record it verbatim, list it once in `losses`
as the same fact (yield factor = 1 ÷ 1,05), and **never apply a second loss
for the same stage on top of it**. If the venue's measurement disagrees with
the waste factor, show both and say which priced the line; changing the
recipe is the manager's step in the app. Hospodskej books a measured yield
loss separately from the recipe, so a difference between the two is
information, not an error to silence.

## Batch yield and portions

`portions_per_batch` comes from the recipe's output quantity or the user, and
may be fractional (2,5 l of sauce at 0,2 l is 12,5 portions). It is not
rounded to make the per-portion figure tidy. A portion size that differs from
what the kitchen actually plates is a question for the chef, not something to
correct silently.

## Drinks

- **Bottled drinks and spirits**: the unit conversion is on the stock card or
  invoice (0,7 l bottle, 0,04 l pour); no loss unless the venue measured one.
- **Draught beer**: a keg never yields 100 %. Only the venue's measured yield
  (from setup) or the user's figure is used. Without one, the cost is a
  labelled lower bound, never presented as the cost.
- **Cocktails**: each component is a line; ice, garnish and syrups made in
  house are semi-finished items or optional lines.

## Saving a measured yield

A weigh test the user reports can be saved to the setup for every future
costing, **only as a saved rule with a yes**: the item, the stage, gross and
net weights, the date and who weighed it, shown first with what it changes
(*"guláš by stál o 3,10 Kč na porci víc"*). Until then it prices this run only.
