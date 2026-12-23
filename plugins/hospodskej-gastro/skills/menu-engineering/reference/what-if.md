# What-if variants

**Variants of the menu the venue already has, never a new menu.** A variant
changes one stated thing, or a stated combination, and is computed beside the
base (the current prices, portions and recipes).

## The three levers

- **Price**: a new gross price; re-compute the net price via the product's VAT
  rate, the CM and the section margin.
- **Portion**: a quantity on one or more recipe lines. Scale the changed line
  from the recipe-cost record, not the total; losses on it are kept as
  recorded.
- **Ingredient swap**: one ingredient for another stock item; re-compute that
  line, the cost, the CM and **the allergens**.

**A swap re-prices from the new item's own price source** (latest named
invoice, else stock average, else placeholder) and re-reads its allergens from
the stock card. A swap that changes allergens fills `allergens_changed`:
*"Svíčková: s rostlinnou šlehačkou odpadá mléko (7), přibývá sója (6). Lístek,
alergenová tabulka a obsluha by musely změnu znát."* Unknown allergens on the
new item are `unknown`, never "none".

## Confirm the count before computing

State the plan and the count, then wait for a yes:

*"Navrhuji 4 varianty: základ, guláš za 239 Kč, panenka 180 g, svíčková
s rostlinnou šlehačkou. Každá zvlášť, bez kombinací. Spočítat?"*

Combinations multiply: three dishes at three prices each is 9 variants one at
a time and 27 combined. **The turn that proposes the variants never also
computes them.**

## Computed at the current mix

Each variant's section margin = Σ over dishes of units in the window × CM
under the variant. **Units stay exactly as sold in the window.** Then the
delta against the base, in Kč bez DPH for the window, and the food cost %.

## "Jak se změní prodeje, nevíme"

**No elasticity is invented.** Every variant is printed with the line *"jak se
změní prodeje, nevíme"*, and the reply says what it means in practice:

*"Guláš za 239 Kč přinese za stejné období o 7 354,20 Kč víc, pokud se ho
prodá stejně. Kolik hostů si ho přestane dávat, z dat nevíme. Vyplatí se,
dokud se ho neprodá o víc než 51 porcí méně (12,5 % prodejů guláše)."*

The **break-even volume** (how many fewer portions the variant can lose before
it earns less than the base) is arithmetic, not a forecast: compute it in code
and label it as such, with the note that guests who skip one dish may order
another.

## What the variants never do

- Re-rank the base classes as if the variant were already real.
- Drop a variant that could not be computed: it stays in the manifest as
  `blocked` with the reason (*"rostlinná šlehačka nemá cenu ani skladovou
  kartu"*).

## Hand-over

When the manager is choosing between variants, write the
**menu-scenario-manifest** and say that `decision-memo` can weigh them against
other criteria (guest perception, the chef's view, allergen consequences).
