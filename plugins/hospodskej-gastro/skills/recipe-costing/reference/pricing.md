# Pricing: cost %, suggested price, contribution margin

## Targets

**The category decides the target**: food `target_food_cost_pct`, beverage
`target_beverage_cost_pct`, `unclassified` none. Else a target confirmed in
setup, with who and when, then a labelled placeholder, else no suggestion and
the key is named (`../../../shared/secrets-and-rates.md`).

## Cost %

Cost % = cost per portion bez DPH ÷ selling price bez DPH × 100, both from the
same run.

The current price comes from the POS product, gross; net = gross ÷ (1 + the
product's VAT rate). If the POS export already gives net, use it and say so.
The cost % at the list price is the one compared with the target; a happy-hour
or menu-deal price is shown beside it when sales data has it.

## Suggested price

In this order, each step printed:

1. **Net suggestion** = cost per portion bez DPH ÷ (target % ÷ 100).
2. **VAT from the product's own source**: the rate set on that product in the
   POS, else the accountant's, **never from memory**. No stated rate: the
   gross steps are blocked and the reply says *"sazba DPH neuvedena"*.
3. **Gross unrounded** = net × (1 + rate).
4. **The venue's rounding rule**: `margin_rules.rounding` (for example
   `"9"`: up to the next price ending in 9 Kč) or the setup's rule. No rule:
   shown unrounded, the missing rule named.

*"Náklad 70,19 Kč ÷ cíl 30 % = 233,96 Kč bez DPH; DPH podle produktu
v pokladně → 262,04 Kč; zaokrouhleno na devítku 269 Kč s DPH."*

**A suggestion built on a `firm: false` record is orientační**, and says
which line makes it so. It is never presented as the price to set.

## Contribution margin

Contribution margin per portion = selling price bez DPH − cost per portion bez
DPH, **in Kč**, at the current price and at the suggested price, always shown
with the cost %.

## What a suggestion is not

- **Not a set price.** The reply says where the change is made and never says
  it was made.
- **Not a market price.** It knows nothing of competitors or of what guests
  will pay, and a price rise may sell fewer portions.
- **Not a reason to change the recipe silently.** If the cost is too high for
  the price the venue wants, the options (smaller portion, cheaper cut, a
  swap) are listed as variants with their cost and any allergen change, never
  applied.
