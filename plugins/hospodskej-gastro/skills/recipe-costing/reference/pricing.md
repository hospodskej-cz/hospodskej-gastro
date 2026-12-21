# Pricing: cost %, suggested price, contribution margin

**The price a dish sells for is the manager's decision.** This file is how the
suggestion is computed so that the decision has a defensible starting point.

## Targets

| Category | Variable | Fallback |
|---|---|---|
| Food | `GASTRO_TARGET_FOOD_COST_PCT` | Target confirmed in setup, with who and when |
| Beverage | `GASTRO_TARGET_BEVERAGE_COST_PCT` | Same |

Resolution follows `../../../shared/secrets-and-rates.md`: environment, then
setup, then a labelled placeholder, else no suggestion and the variable is
named. **The category decides the target**: a coffee priced at the food target
or a dessert at the beverage target is wrong by a wide margin. An
`unclassified` recipe gets no target until the user says which it is.

## Cost %

Cost % = cost per portion bez DPH ÷ selling price bez DPH × 100, both from the
same run.

The current price comes from the POS product, gross; net = gross ÷ (1 + the
product's VAT rate), the rate read from the POS product setup or the
accountant. If the POS export already gives net, use it and say so. A
happy-hour or menu-deal price is not the list price: the cost % at the list
price is the one compared with the target, and the realised one is shown
beside it when sales data has it.

## Suggested price

In this order, each step printed:

1. **Net suggestion** = cost per portion bez DPH ÷ (target % ÷ 100).
2. **VAT from the product's own source**: the rate set on that product in the
   POS, else the accountant's. **Never from memory**; Czech rates for food,
   soft drinks and alcohol changed in 2024 and may change again. No stated
   rate: the gross steps are blocked and the reply says *"sazba DPH
   neuvedena"*.
3. **Gross unrounded** = net × (1 + rate).
4. **The venue's rounding rule**: `GASTRO_MARGIN_RULES.rounding` (for example
   `"9"`: up to the next price ending in 9 Kč) or the setup's rule. No rule:
   shown unrounded, the missing rule named.

*"Náklad 70,19 Kč ÷ cíl 30 % = 233,96 Kč bez DPH; DPH podle produktu
v pokladně → 262,04 Kč; zaokrouhleno na devítku 269 Kč s DPH."*

**A suggestion built on a `firm: false` record is orientační**, and says
which line makes it so. It is never presented as the price to set.

## Contribution margin

Contribution margin per portion = selling price bez DPH − cost per portion bez
DPH, **in Kč**, at the current price and at the suggested price.

Kč matter more than percentages for a menu decision: a steak at 40 % food
cost may leave 170 Kč per plate and a soup at 20 % leave 45 Kč. The manager
needs both numbers. `menu-engineering` ranks dishes by contribution margin in
Kč, not by cost %.

## What a suggestion is not

- **Not a set price.** The record carries `price_state: suggested`, always.
  The manager changes the price in the POS; the reply says where the change is
  made and never says it was made.
- **Not a market price.** Nothing here looks at competitors or what guests
  will pay; that judgment is the manager's, and a price rise that the target
  justifies may still sell fewer portions. `menu-engineering`'s what-if says
  the same: *"jak se změní prodeje, nevíme"*.
- **Not a reason to change the recipe silently.** If the cost is too high for
  the price the venue wants, the options (smaller portion, cheaper cut, a
  swap) are listed as variants for the manager or the chef, with their cost
  and any allergen change, never applied.

## The figures block

Every number in this file's steps goes in the run's figures block: cost per
portion, target and its source, net suggestion, VAT rate and its source,
gross unrounded, rounding rule, suggested gross, current price and its
source, both cost %, both contribution margins.
