---
name: menu-engineering
description: "Classifies the dishes of one menu section by popularity and contribution margin, from a POS item-sales export and recipe-cost records: popularity is each dish's share of units sold against the 70 % rule or the venue's threshold, contribution margin per dish in Kč against the section's weighted average. Puts every costed dish into one of four classes with plain Czech names and what each usually calls for, states grain and window, and lists dishes without a recipe or cost instead of classifying them. Builds what-if variants (price, portion, ingredient swap) only after the variant count is confirmed, computes each at the current mix, never overwrites a recipe or price, and says it does not know how sales would change. Hands a menu scenario manifest to decision-memo. Use when someone says \"které jídlo nevydělává\", \"co vyhodit z lístku\", \"udělej menu engineering\", \"co když zdražíme guláš o dvacku\", \"vyplatí se menší porce?\", \"which dishes should we drop\", \"what if we raise prices\"."
compatibility: "Requires a POS item-sales export. Per-dish units sold come only from that export, through data-consolidate (venue-dataset sales_lines): the Hospodskej connector gives revenue, voids and cancelled bills only as summaries and has no per-product sales. Where the connector is live, list_recipes and get_recipe show which products have a recipe. Costs come from recipe-costing's recipe-cost records. Without a POS item-sales export the matrix cannot be built, and the skill says so and names the export to ask for."
---

# Menu Engineering

Classifies on **contribution margin in Kč and share of units**, one comparable
section at a time, and builds what-if variants that never touch the real menu
and never pretend to know how guests will react.

**Quick start**

```
→ One section, one window, stated grain. No recipe or no cost: listed, not classified
→ Popularity vs 70 % × (1 ÷ dishes in section); margin in Kč vs the weighted average
→ What-if: confirm the variant count first. Base never overwritten. "Jak se změní prodeje, nevíme."
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: menu sections, the business-day boundary, the last menu change,
and any popularity threshold the venue chose.

| Input | Source |
|---|---|
| Units sold and price charged per dish, per business day | A POS item-sales export (prodeje po položkách) through `data-consolidate` (`sales_lines`, `../../shared/contracts/venue-dataset.md`). The Hospodskej connector has no per-dish sales, only summaries |
| Which products have a recipe, and the mapping | `list_recipes`, `get_recipe`, else the export and the recipe-cost records |
| Cost per portion | `recipe-costing`, `../../shared/contracts/recipe-cost.md` |
| Product VAT rate (gross to net) | POS product setup, in the export |
| Menu sections and the last menu change | Venue setup, or the manager |

## Workflow

### Step 1 — Section, window, grain

**Compare like with like.** Mains with mains, desserts with desserts, drinks
apart from food. The polední menu is its own section; rotating items from the
daily offer (denní nabídka) are listed as `daily_offer`, not classified
against a fixed card. State the grain (dish, or dish × daypart when lunch and
dinner sell differently) and the window: by default the last 28 complete
business days, or since the last menu change if that is shorter, with the
boundary from setup.

**A dish on the card for only part of the window is `short_history`**: listed
with its days on the card, classified only if the manager agrees, and then
flagged. Days it was 86'd lower its units; when the data shows them, say so.

### Step 2 — The sales mix

**Units per dish from the POS item-sales export, in code.** Exclude staff
meals (personální strava), storna, items given on the house and test bills,
and report each exclusion with its count. Use the **realised** average net
price where discounts or happy hour apply, and say when list prices were used
instead.

**Check the product-to-recipe mapping before trusting it.** A POS product
linked to the wrong recipe moves both units and cost to the wrong dish; name
drift ("Guláš s knedl." vs "Hovězí guláš") is reported, not guessed.

### Step 3 — Cost per dish

**One current recipe-cost record per dish.** A dish without a record is listed
as `no_cost`, with an offer to run `recipe-costing` for those dishes first, as
one batch. A product with no recipe at all is `no_recipe`. A record older than
the newest invoice for one of its ingredients is flagged stale. A
`firm: false` record classifies with its placeholder named beside the dish.

### Step 4 — Classify

**Popularity against the 70 % rule, contribution margin against the weighted
average.** Read `reference/matrix.md` before classifying.

### Step 5 — Report the classes

Plain Czech names, the numbers behind each, and what the class usually calls
for, as a suggestion:

*"Vepřová panenka: příspěvek 172,35 Kč, ale jen 10,2 % prodejů, tedy Hádanka:
stojí za lepší místo na lístku a doporučení obsluhy, ne za vyřazení. Burger
týdne nemá recepturu, nehodnotím ho."*

**The class is not the decision**: that is the manager's and the chef's. A
Propadák can be the only vegan main or the dish a coeliac guest can safely
eat; say so when the menu shows it.

### Step 6 — What-if variants

**Variants of the existing menu only**: a price change, a portion change, an
ingredient swap, or a stated combination, computed at the current mix after
the variant count got a yes. Read `reference/what-if.md`.

## Approval gates

Per `../../shared/approval-gates.md`:

- **The variant count is confirmed before any variant is computed**, and
  recorded with who and when.
- **Nothing changes on the menu.** The reply says exactly what would change
  and where (the POS for prices, the recipe editor in the Hospodskej app for
  portions and ingredients), and that the manager makes the change.
- The manifest leaves as `draft`; when the manager accepts the variants as
  options, ask who.

## Output

Per `../../shared/replies.md` and `../../shared/artifact-style.md`: a report
page `menu-engineering-<venue>-<from>_<to>.html` (the class table with units,
share, net price, cost, contribution margin and class; the excluded dishes
with reasons) and a short reply. The manifest is saved as
`menu-scenare/<scenario_ref>.manifest.yaml` per
`../../shared/contracts/menu-scenario-manifest.md`.

## Edge cases and failure modes

- **A dish whose cost exceeds its net price**: listed first, with the loss
  per plate; it is not a class, it is a problem.
- **Two sizes of one dish**: separate POS products stay separate rows unless
  the manager states a merge rule.
- **Combos** ("polévka + hlavní za 179 Kč"): the combo is its own item; its
  components are not priced separately without a rule the manager states.
- **Under about 10 units in the window**: flagged as too few to classify with
  confidence.
- **Seasonal dishes**: say when the window straddles the season.

## Degradation

| Not available | What happens |
|---|---|
| POS item-sales export | **The matrix cannot be built.** The reply says so plainly and names the export to ask for (prodeje po položkách for the window). Units from memory or estimates are never used |
| Product VAT source | CM only where the POS gives net prices, else blocked |
| Last menu change date | The 28-day window, with the caveat that a menu change inside it would bias it |

## Chain position

**Not part of a named chain.** Consumes **venue-dataset** and **recipe-cost**;
produces the **menu-scenario-manifest** for `decision-memo`.

## Reference files

- `reference/matrix.md`: Step 4, always, before classifying
- `reference/what-if.md`: Step 6, before stating the variant count
- `../../shared/computed-figures.md`: Steps 2 to 6
