# Menu scenario manifest

The hand-over from menu engineering to a decision: the existing menu as the
base, and a confirmed set of variants of it (a price change, a smaller
portion, an ingredient swap), each with its contribution margin computed at
the **current sales mix**. It carries no criteria, weights or scores; those
belong to the decision matrix `decision-memo` loads separately. It must be
fillable by hand in a spreadsheet, so a manager can hand `decision-memo` five
dishes with units copied from the POS's own item report and their costs.
The units always come from the POS (an item-sales export or its item report);
the Hospodskej connector has no per-dish sales, and units from memory are
never a source.

`contract_version: 1`

**Producer:** `menu-engineering`. **Consumer:** `decision-memo`. Rules 1-10
of [README.md](README.md) apply.

## The constraint that shapes it

**No elasticity is modelled, and the manifest says so in a field.** Every
variant is computed as if guests kept buying exactly what they bought in the
window. That is the only honest assumption available without a price test,
and it is wrong in a known direction for price rises. The constant line
`"jak se změní prodeje, nevíme"` travels with the manifest so it reaches the
memo's residual risks, not a footnote.

**The base is never overwritten.** Variants are computed beside it; no recipe,
portion or POS price is changed by producing or consuming this manifest.

## Header

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id` / `venue_name` | string | Required | Rule 7 |
| `scenario_ref` | string | Required | `MS-<YYYYMMDD>-<slug>` |
| `base` | object | Required | `menu_sections` (list), `window` {`from`, `to`, `business_days`, `day_boundary`}, `grain` (`dish` / `dish_daypart`), `sales_source` (the POS item-sales export file or item report, with `as_of`), `units_total`, `prices_as_of` |
| `exclusions_applied` | list of strings | Required, may be empty | What was taken out of the mix and why: "personální strava", "storna", "zdarma na podnik" |
| `levers` | list | Required | Each: `lever` (`price` / `portion` / `ingredient_swap`), `dish_verbatim`, `dish_normalized`, `values`, `unit`, `values_source` (who asked for them) |
| `variant_count` | integer | Required | Including the base |
| `variant_count_confirmed` | boolean | Required | Whether the manager said yes to the count before computation. With `confirmed_by`, `confirmed_at` |
| `demand_assumption` | string | Required | Always `current_mix_unchanged` |
| `elasticity_note` | string | Required | Always `"jak se změní prodeje, nevíme"` |
| `excluded_dishes` | list | Required, may be empty | Each: `dish_verbatim`, `reason` (`no_recipe`, `no_cost`, `no_price`, `short_history`, `daily_offer`), `units_in_window` |
| `approval_state` / `approved_by` / `approved_at` | enum / string / timestamp | Required | Rule 8. The producer emits `draft`. Approved means the manager accepts these variants as the options to compare, not any change to the menu |

## Variant rows

One row per variant. The base is row `V-000`.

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
is filled for every ingredient swap. A swap that changes a dish's allergens
changes what the menu, the staff and the allergen sheet must say; it is a
consequence the decision has to see, not a detail.

## Worked example

Main courses at Bistro U Lípy, 28 business days, three variants requested by
the owner, no analysis of demand.

```yaml
contract_version: 1
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
scenario_ref: MS-20261219-hlavni-jidla
base:
  menu_sections: ["Hlavní jídla"]
  window: { from: 2026-11-17, to: 2026-12-14, business_days: 28, day_boundary: "04:00" }
  grain: dish
  sales_source: { source: "export Dotykačka prodeje-polozky-2026-11-17_2026-12-14.csv", as_of: 2026-12-15T08:10:00+01:00 }
  units_total: 1445
  prices_as_of: 2026-12-14
exclusions_applied: ["personální strava (31 ks)", "storna (12 ks)"]
levers:
  - { lever: price, dish_verbatim: "Guláš s knedl.", dish_normalized: gulas-s-knedlikem, values: [239], unit: "Kč s DPH", values_source: "majitel, chat 19. 12." }
  - { lever: portion, dish_verbatim: "Vepřová panenka", dish_normalized: veprova-panenka, values: [0.180], unit: kg, values_source: "majitel, chat 19. 12." }
  - { lever: ingredient_swap, dish_verbatim: "Svíčková na smetaně", dish_normalized: svickova, values: ["smetana 33 % -> rostlinná alternativa (skladová karta Rostlinná šlehačka 31 %)"], unit: null, values_source: "šéfkuchař, chat 19. 12." }
variant_count: 4
variant_count_confirmed: true
confirmed_by: "Petr Lípa"
confirmed_at: 2026-12-19T11:02:00+01:00
demand_assumption: current_mix_unchanged
elasticity_note: "jak se změní prodeje, nevíme"
excluded_dishes:
  - { dish_verbatim: "Burger týdne", reason: no_recipe, units_in_window: 96 }
  - { dish_verbatim: "Polévka dne", reason: daily_offer, units_in_window: 610 }
approval_state: draft
approved_by: not given
approved_at: null
variants:
  - variant_id: V-000
    kind: base
    changes: []
    status: computed
    status_detail: null
    properties:
      margin_total_net: { value: 194567.90, currency: CZK, vat_basis: net }
      margin_delta_vs_base_net: { value: 0.00, currency: CZK, vat_basis: net }
      food_cost_pct: 34.62
      changed_dishes: []
      allergens_changed: []
    recipe_cost_refs: [bistro-u-lipy_gulas-s-knedlikem_2026-12-19, bistro-u-lipy_svickova_2026-12-19, bistro-u-lipy_veprova-panenka_2026-12-19, bistro-u-lipy_smazeny-syr_2026-12-19]
    source_ref: "menu-engineering 2026-12-19, menu-engineering-bistro-u-lipy-2026-11-17_2026-12-14.html"
  - variant_id: V-001
    kind: price
    changes:
      - { dish_normalized: gulas-s-knedlikem, dish_verbatim: "Guláš s knedl.", field: price_gross, from: 219, to: 239, unit: "Kč", vat_basis: gross }
    status: computed
    status_detail: null
    properties:
      margin_total_net: { value: 201922.10, currency: CZK, vat_basis: net }
      margin_delta_vs_base_net: { value: 7354.20, currency: CZK, vat_basis: net }
      food_cost_pct: 33.78
      changed_dishes:
        - { dish: gulas-s-knedlikem, units: 412, price_net: 213.39, cost_net: 70.19, cm_net: 143.20 }
      allergens_changed: []
    recipe_cost_refs: [bistro-u-lipy_gulas-s-knedlikem_2026-12-19]
    source_ref: "menu-engineering 2026-12-19, varianta V-001"
  - variant_id: V-002
    kind: portion
    changes:
      - { dish_normalized: veprova-panenka, dish_verbatim: "Vepřová panenka", field: portion_qty, from: 0.200, to: 0.180, unit: kg, vat_basis: null }
    status: computed
    status_detail: null
    properties:
      margin_total_net: { value: 195719.34, currency: CZK, vat_basis: net }
      margin_delta_vs_base_net: { value: 1151.44, currency: CZK, vat_basis: net }
      food_cost_pct: 34.23
      changed_dishes:
        - { dish: veprova-panenka, units: 148, price_net: 293.75, cost_net: 113.62, cm_net: 180.13 }
      allergens_changed: []
    recipe_cost_refs: [bistro-u-lipy_veprova-panenka_2026-12-19]
    source_ref: "menu-engineering 2026-12-19, varianta V-002"
  - variant_id: V-003
    kind: ingredient_swap
    changes:
      - { dish_normalized: svickova, dish_verbatim: "Svíčková na smetaně", field: ingredient, from: "Smetana ke šlehání 33 %", to: "Rostlinná šlehačka 31 %", unit: null, vat_basis: null }
    status: computed
    status_detail: null
    properties:
      margin_total_net: { value: 195516.90, currency: CZK, vat_basis: net }
      margin_delta_vs_base_net: { value: 949.00, currency: CZK, vat_basis: net }
      food_cost_pct: 34.30
      changed_dishes:
        - { dish: svickova, units: 365, price_net: 222.32, cost_net: 81.50, cm_net: 140.82 }
      allergens_changed:
        - { dish: svickova, added: [6], removed: [7] }
    recipe_cost_refs: [bistro-u-lipy_svickova_2026-12-19]
    source_ref: "menu-engineering 2026-12-19, varianta V-003"
```

The VAT used to turn POS gross prices into net came from the POS product
setup in the export; this example does not set any rate.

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
