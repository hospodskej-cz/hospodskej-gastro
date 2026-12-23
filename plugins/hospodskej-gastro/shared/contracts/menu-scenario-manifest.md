# Menu scenario manifest

The hand-over from menu engineering to a decision: the existing menu as the
base, and a confirmed set of variants of it. It carries no criteria, weights,
scores or recommendation. It must be fillable by hand in a spreadsheet, with units copied
from the POS's own item report. The units always come from the POS (an
item-sales export or its item report); the Hospodskej connector has no
per-dish sales, and units from memory are never a source.

`contract_version: 1`

**Producer:** `menu-engineering`. **Consumer:** `decision-memo`. The rules of
[README.md](README.md) apply.

## The constraint that shapes it

**No elasticity is modelled, and the manifest says so in a field.** Every
variant is computed as if guests kept buying exactly what they bought in the
window, which is wrong in a known direction for price rises.

**The base is never overwritten.** No recipe, portion or POS price is changed
by producing or consuming this manifest.

## Header

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id` / `venue_name` | string | Required | Rule 7 |
| `scenario_ref` | string | Required | `MS-<YYYYMMDD>-<slug>` |
| `base` | object | Required | `menu_sections` (list), `window` {`from`, `to`, `business_days`, `day_boundary`}, `grain` (`dish` / `dish_daypart`), `sales_source` (the POS item-sales export file or item report, with `as_of`), `units_total`, `prices_as_of` |
| `exclusions_applied` | list of strings | Required, may be empty | What was taken out of the mix, with counts: "personální strava", "storna", "zdarma na podnik" |
| `levers` | list | Required | Each: `lever` (`price` / `portion` / `ingredient_swap`), `dish_verbatim`, `dish_normalized`, `values`, `unit`, `values_source` (who asked for them) |
| `variant_count` | integer | Required | Including the base |
| `variant_count_confirmed` | boolean | Required | Whether the manager said yes to the count before computation. With `confirmed_by`, `confirmed_at` |
| `demand_assumption` | string | Required | Always `current_mix_unchanged` |
| `elasticity_note` | string | Required | Always `"jak se změní prodeje, nevíme"` |
| `excluded_dishes` | list | Required, may be empty | Each: `dish_verbatim`, `reason` (`no_recipe`, `no_cost`, `no_price`, `short_history`, `daily_offer`), `units_in_window` |
| `approval_state` / `approved_by` / `approved_at` | enum / string / timestamp | Required | Rule 8. The producer emits `draft`. Approved means the manager accepts these variants as the options to compare, not any change to the menu |

## Variant rows

One row per variant, in the list `variants`. The base is row `V-000`.

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `variant_id` | string | Required | Stable: `V-000` base, then `V-001`... |
| `kind` | enum | Required | `base`, `price`, `portion`, `ingredient_swap`, `combined` |
| `changes` | list | Required, empty for the base | Each: `dish_normalized`, `dish_verbatim`, `field` (`price_gross`, `portion_qty`, `ingredient`), `from`, `to`, `unit`, `vat_basis` where money |
| `status` | enum | Required | `computed`, `blocked`, `skipped`, `hand_authored` |
| `status_detail` | string or null | Required when not `computed` | Why: "svíčková nemá cenu smetany z faktury ani skladu" |
| `properties` | object | Degrades | See below. Absent values are absent, never 0 |
| `recipe_cost_refs` | list of strings | Degrades | `record_key` of each recipe-cost record used |
| `source_ref` | string | Required | Run and file the row's numbers came from. A row without it is not scored |

### `properties`

```yaml
properties:
  margin_total_net: { value: 201922.10, currency: CZK, vat_basis: net }
  margin_delta_vs_base_net: { value: 7354.20, currency: CZK, vat_basis: net }
  food_cost_pct: 33.78
  changed_dishes:
    - { dish: gulas-s-knedlikem, units: 412, price_net: 213.39, cost_net: 70.19, cm_net: 143.20 }
  allergens_changed: []
```

`allergens_changed` (each: `dish`, `added`, `removed`, or `unknown: true`)
is filled for every ingredient swap: the menu, the staff and the allergen
sheet would have to change with it.

## Missing behaviour for the consumer

| Situation | What `decision-memo` does |
|---|---|
| `status` is `blocked` or `skipped` | Lists the variant as an unevaluated option, excluded from the ranking, and says so |
| A `properties` value absent | The option is unscored on that criterion. Never treated as 0 |
| `source_ref` absent on a row | Blocks that row |
| `variant_count_confirmed: false` | Degrades; the memo notes the variant set was never confirmed |
| `demand_assumption` / `elasticity_note` | Always carried into residual risks, word for word |
| `allergens_changed` non-empty or `unknown` | A residual risk and, where the matrix has a guest-safety criterion, an input to it |
| `excluded_dishes` non-empty | The memo says which dishes the comparison did not cover |
