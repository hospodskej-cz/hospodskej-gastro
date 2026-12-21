# What-if variants

**Variants of the menu the venue already has, never a new menu.** The base is
the current card with its current prices, portions and recipes. A variant
changes one stated thing, or a stated combination, and is computed beside the
base. That constraint is what makes the result reviewable.

## The three levers

| Lever | What changes | What is re-computed | Never |
|---|---|---|---|
| Price | A dish's gross price | Net price via the product's VAT rate, CM per dish, section margin | The POS price |
| Portion | A quantity on one or more recipe lines | The recipe-cost lines scaled from the record, cost per portion, CM | The recipe in Hospodskej |
| Ingredient swap | One ingredient for another stock item | That line's price from the new item's invoice or stock card, cost, CM, **allergens** | The base recipe; an allergen list assumed unchanged |

**Portion changes scale the record's lines, not the total.** Cutting the meat
on a pork tenderloin plate from 200 to 180 g changes the meat line; the sides
and the sauce stay. Losses on the scaled line are kept as recorded.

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
a time and 27 combined. Show the number before it exists. **The turn that
proposes the variants never also computes them**; the yes comes first
(`../../../shared/approval-gates.md`). The count and who confirmed it go into
the manifest.

## Computed at the current mix

Each variant's section margin = Σ over dishes of units in the window × CM
under the variant. **Units stay exactly as sold in the window.** Then the
delta against the base, in Kč bez DPH for the window, and the food cost %.

Worked from the base in `matrix.md` (section margin 194 567,90 Kč):

| Variant | Change | Section margin | Delta vs base | Food cost % |
|---|---|---|---|---|
| V-000 | základ | 194 567,90 | 0,00 | 34,62 % |
| V-001 | guláš 219 → 239 Kč s DPH | 201 922,10 | +7 354,20 | 33,78 % |
| V-002 | panenka 200 → 180 g | 195 719,34 | +1 151,44 | 34,23 % |
| V-003 | svíčková, rostlinná šlehačka | 195 516,90 | +949,00 | 34,30 % |

## "Jak se změní prodeje, nevíme"

**No elasticity is invented.** Nothing in a POS export says how many guests
stop ordering goulash at 239 Kč, or notice a smaller tenderloin. Every variant
is printed with the line *"jak se změní prodeje, nevíme"*, and the reply says
what it means in practice:

*"Guláš za 239 Kč přinese za stejné období o 7 354,20 Kč víc, pokud se ho
prodá stejně. Kolik hostů si ho přestane dávat, z dat nevíme. Vyplatí se,
dokud se ho neprodá o víc než 51 porcí méně (12,5 % prodejů guláše)."*

That last sentence is allowed because it is arithmetic, not a forecast: the
**break-even volume** (how many fewer portions the variant can lose before it
earns less than the base) is computed in code and labelled as such, with the
note that guests who skip one dish may order another. It is the most useful
number a manager can take into a price decision, and it claims nothing about
guests.

## What the variants never do

- Overwrite a recipe, a portion or a POS price. The reply names where each
  change would be made if the manager decides to.
- Re-rank the base classes as if the variant were already real.
- Drop a variant that could not be computed: it stays in the manifest as
  `blocked` with the reason (*"rostlinná šlehačka nemá cenu ani skladovou
  kartu"*).

## Hand-over

When the manager is choosing between variants, write the
**menu-scenario-manifest** (`../../../shared/contracts/menu-scenario-manifest.md`)
and say that `decision-memo` can weigh them against other criteria (guest
perception, the chef's view, allergen consequences). The manifest carries the
numbers and the elasticity line; it carries no weights and no
recommendation.
