---
name: menu-engineering
description: "Classifies the dishes of one menu section by popularity and contribution margin, from a POS item-sales export and recipe-cost records: popularity is each dish's share of units sold against the 70 % rule or the venue's threshold, contribution margin per dish in Kč against the section's weighted average. Puts every costed dish into one of four classes with plain Czech names and what each usually calls for, states grain and window, and lists dishes without a recipe or cost instead of classifying them. Builds what-if variants (price, portion, ingredient swap) only after the variant count is confirmed, computes each at the current mix, never overwrites a recipe or price, and says it does not know how sales would change. Hands a menu scenario manifest to decision-memo. Use when someone says \"které jídlo nevydělává\", \"co vyhodit z lístku\", \"udělej menu engineering\", \"co když zdražíme guláš o dvacku\", \"vyplatí se menší porce?\", \"which dishes should we drop\", \"what if we raise prices\"."
compatibility: "Requires a POS item-sales export. Per-dish units sold come only from that export, through data-consolidate (venue-dataset sales_lines): the Hospodskej connector gives revenue, voids and cancelled bills only as summaries and has no per-product sales. Where the connector is live, list_recipes and get_recipe show which products have a recipe. Costs come from recipe-costing's recipe-cost records. Without a POS item-sales export the matrix cannot be built, and the skill says so and names the export to ask for."
---

# Menu Engineering

A menu grows by addition. Dishes go on when the chef has an idea and rarely
come off, because nobody can say which ones carry the kitchen and which ones
only fill the card. The manager's instinct is usually "smažák sells, so it
earns", and it is half right: it sells the most, and may earn less per plate
than anything else on the card.

Done by eye, it goes wrong in the same places: dishes ranked by food cost %
instead of Kč left per plate; the 149 Kč polední menu compared with 300 Kč
à la carte mains; staff meals counted as sales; a dish that has been on the
card nine days out of twenty-eight called unpopular; and a "what if we add
20 Kč to the goulash" that silently assumes every guest keeps ordering it,
presented as if it were a forecast.

This skill classifies on **contribution margin in Kč and share of units**, for
one comparable section at a time, and builds what-if variants that never touch
the real menu and never pretend to know how guests will react.

**Quick start**

```
→ One section, one window. State the grain and the business-day boundary
→ Mix from POS lines: staff meals, storna, comps excluded, and counted
→ Cost from recipe-cost records. No recipe or no cost: listed, not classified
→ Popularity: share of units vs 70 % × (1 ÷ dishes in section), or the venue's threshold
→ Contribution margin in Kč vs the section's weighted average
→ Four classes, plain Czech names, what each usually calls for
→ What-if: confirm the variant count first. Current mix. Base never overwritten
→ "Jak se změní prodeje, nevíme." Every time
→ A decision to make? Hand the manifest to decision-memo
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: menu sections, the business-day boundary, the last menu change,
and any popularity threshold the venue chose.

| Input | Source | Form |
|---|---|---|
| Units sold and price charged per dish, per business day | A POS item-sales export (prodeje po položkách) through `data-consolidate` (`sales_lines`). The Hospodskej connector has no per-dish sales, only summaries | `../../shared/contracts/venue-dataset.md` |
| Which products have a recipe, and the mapping | `list_recipes`, `get_recipe`, the dataset's `recipes` | Connector, dataset |
| Cost per portion | `recipe-costing` | `../../shared/contracts/recipe-cost.md` |
| Product VAT rate (gross to net) | POS product setup | Export |
| Menu sections and the last menu change | Venue setup, or the manager | Config |
| Variant values (prices, portions, swaps) | The manager or chef, in the run | Conversation |

## Workflow

### Step 1 — Section, window, grain

**Compare like with like.** Mains with mains, desserts with desserts, drinks
apart from food (they carry a different target). The polední menu is its own
section; rotating items from the daily offer (denní nabídka) are listed as
`daily_offer`, not classified against a fixed card. State the grain (dish, or
dish × daypart when lunch and dinner sell differently) and the window: by
default the last 28 complete business days, or since the last menu change if
that is shorter, with the boundary from setup.

**A dish on the card for only part of the window is `short_history`**: listed
with its days on the card, classified only if the manager agrees, and then
flagged. Days it was 86'd lower its units; when the data shows them, say so.

### Step 2 — The sales mix

**Units per dish from the POS item-sales export, in code** (the connector's
revenue figures are summaries and cannot split by dish). Exclude staff meals
(personální strava), storna, items given on the house and test bills, and
report each exclusion with its count; never narrow the mix silently. Use the
**realised** average net price where discounts or happy hour apply, and say
when list prices were used instead.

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
average**, both computed in code from the same run. Read
`reference/matrix.md` before classifying: the formulas, ties at the
threshold, and why sections of three dishes or fewer cannot use the rule.

### Step 5 — Report the classes

Plain Czech names, the numbers behind each, and what the class usually calls
for, as a suggestion:

*"Hlavní jídla, 17. 11.-14. 12. (28 provozních dní, 1 445 porcí bez personálky
a storen). Práh oblíbenosti 17,5 % prodaných porcí, průměrný příspěvek
134,65 Kč na porci. Vepřová panenka: příspěvek 172,35 Kč, ale jen 10,2 %
prodejů, tedy Hádanka: stojí za lepší místo na lístku a doporučení obsluhy,
ne za vyřazení. Burger týdne nemá recepturu, nehodnotím ho."*

**The class is not the decision.** A Propadák can be the only vegan main or
the dish a coeliac guest can safely eat; say so when the menu shows it.

### Step 6 — What-if variants

**Variants of the existing menu only: a price change, a portion change, an
ingredient swap, or a stated combination.** Before computing, state the
variant count and get a yes: three dishes at three prices each is nine
variants, combined it is twenty-seven. Each variant is computed at the current
mix, never written to a recipe or the POS, and carries the line **"jak se
změní prodeje, nevíme"**. An ingredient swap that changes allergens says
which. Read `reference/what-if.md`.

When the manager is weighing a choice, hand the variants to `decision-memo`
as a **menu scenario manifest**.

## Approval gates

Per `../../shared/approval-gates.md`:

- **The variant count is confirmed before any variant is computed.** Recorded
  as `variant_count_confirmed` with who and when.
- **Nothing changes on the menu.** No price, portion or recipe is changed by
  this skill; the reply says exactly what would change and where (the POS for
  prices, the recipe editor in the Hospodskej app for portions and
  ingredients), and that the manager makes the change.
- The manifest leaves as `approval_state: draft`; when the manager accepts the
  variants as options, ask who.

## Output

Per `../../shared/replies.md` and `../../shared/artifact-style.md`: a report
page `menu-engineering-<venue>-<from>_<to>.html` (header, freshness banner,
the class table with units, share, net price, cost, contribution margin and
class, the excluded dishes with reasons, the figures block), and a reply of
about 150 words that ends with the offered line. The manifest is saved as
`menu-scenare/<scenario_ref>.manifest.yaml` per
`../../shared/contracts/menu-scenario-manifest.md`.

## Edge cases and failure modes

- **A dish whose cost exceeds its net price**: listed first, with the loss
  per plate; it is not a class, it is a problem.
- **Two sizes of one dish** (half portion, 0,3 / 0,5 l): separate POS
  products stay separate rows unless the manager states a merge rule.
- **Combos** ("polévka + hlavní za 179 Kč"): the combo is its own item; its
  components are not priced separately without a rule the manager states.
- **Under about 10 units in the window**: flagged as too few to classify with
  confidence.
- **Seasonal dishes**: a window that straddles the season is said to.
- **A POS export missing one terminal**: the mix is partial, said with which
  terminal (`../../shared/absent-is-not-zero.md`); never scaled up.

## Degradation

| Not available | What happens |
|---|---|
| POS item-sales export | **The matrix cannot be built.** The reply says so plainly and names the export to ask for (prodeje po položkách for the window). The connector's revenue summaries do not split by dish; units from memory or estimates are never used |
| Hospodskej connector | No `list_recipes` check; the product-to-recipe mapping comes from the export and the recipe-cost records |
| Recipe-cost records | Dishes listed `no_cost`; classification only for those costed, said so |
| Product VAT source | Net prices cannot be derived; CM only where the POS gives net, else blocked |
| Venue threshold | 70 % rule, stated as the default |
| Last menu change date | The 28-day window, with the caveat that a menu change inside it would bias it |

## Chain position

**Not part of a named chain.** Consumes **venue-dataset** and **recipe-cost**;
produces the **menu-scenario-manifest** for `decision-memo`.

## Reference files

| File | Load when |
|---|---|
| `reference/matrix.md` | Step 4: always, before classifying |
| `reference/what-if.md` | Step 6: before stating the variant count |
| `../../shared/contracts/menu-scenario-manifest.md` | Step 6: the hand-over shape |
| `../../shared/contracts/recipe-cost.md` | Step 3: `firm`, staleness, missing cost |
| `../../shared/computed-figures.md` | Steps 2 to 6: the figures block |
