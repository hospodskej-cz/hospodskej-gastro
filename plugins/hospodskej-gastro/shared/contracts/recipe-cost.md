# Recipe cost

What one portion of one dish or drink costs the venue, line by line, at prices
the venue actually paid, with every yield and loss tagged by where it came
from, and optionally a suggested selling price. It is the record an event
offer prices food from and the record menu engineering computes contribution
margin from, so its first duty is to say how firm it is: a cost built on a
placeholder price, or on a yield nobody measured, says so in fields a consumer
reads, not only in prose.

`contract_version: 1`

**Producer:** `recipe-costing`. **Consumers:** `event-quote`,
`menu-engineering`. Rules 1-10 of [README.md](README.md) apply.

## Header

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id` / `venue_name` | string | Required | Rule 7 |
| `record_key` | string | Required | `<venue_id>_<recipe_name_normalized>_<costed_on>`. A re-run on the same day overwrites |
| `recipe_id` | string or null | Degrades | Hospodskej recipe id when the recipe came from `get_recipe` |
| `recipe_name_verbatim` / `recipe_name_normalized` | string | Required | Rule 3. The POS product name, if different, goes in `pos_product_verbatim` |
| `recipe_source` | enum | Required | `hospodskej`, `file`, `user`. With `recipe_source_ref` (tool call and id, or file name) and `recipe_updated_at` |
| `recipe_kind` | enum | Required | `sale` (sold as is) or `semi_finished` (polotovar, priced into other recipes) |
| `cost_category` | enum | Required | `food`, `beverage`, `unclassified`. With `category_basis` (recipe category, POS category, user). `unclassified` gets no target % |
| `cost_scenario` | enum | Required | `current` (prices paid) or `supplier_bid` (costed at a bid on request, never the venue's current cost) |
| `costed_at` | timestamp with zone | Required | Rule 4 |
| `data_as_of` | object | Required | Newest invoice date read, stock card read time, recipe version |

## Yield and portion

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `batch_yield` | object | Required | `quantity`, `unit`, `basis` (`measured` / `assumed`), `source` (`recipe` / `venue_measurement` / `user`), `source_ref`. In Hospodskej this is the recipe's `output_quantity` |
| `portion` | object | Required | `quantity`, `unit`, `portions_per_batch`, `basis`, `source`, `source_ref` |

**There is no yield without a source.** A yield the recipe, the venue's own
weighing or the user did not give is not written; the record stops at the
batch cost and says which yield is missing.

## Lines

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `line_no` | integer | Required | |
| `ingredient_verbatim` / `ingredient_normalized` | string | Required | Rule 3 |
| `stock_item_id` | string or null | Degrades | Null: no stock link, so no stock price and no catalogue allergens |
| `qty_in_recipe` | object | Required | `value`, `unit`, `qty_type` (`gross`: as bought, before cleaning / `net`: cleaned or cooked) |
| `losses` | list | Degrades | Each: `stage` (`trim`, `cooking`, `portioning`, `other`), `yield_factor` (share kept, 0-1), `basis` (`measured` / `assumed`), `source` (`recipe` / `venue_measurement` / `user`), `source_ref` |
| `waste_factor` | number or null | Optional | Hospodskej's multiplier as stored on the recipe line (1.05 = 5 % extra bought). Recorded verbatim and listed once in `losses` as the same fact (`yield_factor` = 1 ÷ `waste_factor`). Applied once, never again for the same stage |
| `priced_qty` | object or null | Degrades | Quantity bought, in the stock unit, computed. Null when a needed conversion is not stated |
| `unit_conversion` | object or null | Degrades | `from_unit`, `to_unit`, `factor`, `source` (stock item or invoice line). Null when units match. A needed but unstated conversion leaves the line unpriced: "jednotka nesedí" |
| `price` | object | Required | `value` or null, `currency: CZK`, `vat_basis: net`, `per_unit`, `basis` (see enums), `invoice` {`invoice_id`, `invoice_number_verbatim`, `supplier_verbatim`, `invoice_date`} when basis is `invoice`, `as_of`, `age_days` |
| `line_cost` | object or null | Degrades | `value`, `currency: CZK`, `vat_basis: net`. Null when the price or quantity is missing. Never 0 |
| `is_optional` | boolean | Optional | Garnish "dle chuti" lines; costed if priced, never counted as missing |
| `allergens` / `allergens_known` | list of EU codes 1-14 / boolean | Required | From the stock item's catalogue. `allergens_known: false` when the item has none entered |
| `source_ref` | string | Required | Recipe line, invoice line or stock card read |

## Totals

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `batch_cost_net` | money or null | Degrades | Null when any non-optional line has no cost |
| `cost_per_portion_net` | money or null | Degrades | Null on the same condition. Never scaled up from the priced lines |
| `cost_per_portion_known_lines_net` | money or null | Degrades | Priced lines only, labelled partial, shown with `lines_priced` |
| `lines_priced` | string | Required | "4 z 5" |
| `price_basis_counts` | object | Required | Lines per basis |
| `oldest_price_date` | date or null | Degrades | The stalest price in the cost |
| `firm` | boolean | Required | True only when every non-optional line is priced from `invoice` or `stock_avg` and `cost_scenario` is `current`. A `placeholder`, `supplier_bid` or `missing` line makes it false |
| `yield_basis_summary` | string | Required | "výtěžnost: změřená 1, předpokládaná 2" |
| `allergens_union` / `allergens_complete` | list / boolean | Required | `allergens_complete: false` when any line has `allergens_known: false`: the dish may never be called "bez alergenů" |
| `cross_check` | object or null | Optional | `estimate_recipe_cost` result (`cost_per_portion`, `has_missing_prices`) as that tool's claim. It prices at stock average, then last purchase price |
| `figures_ref` | string | Required | Where the figures block of this run is |

## Pricing (optional block)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `target_pct` | object or null | Degrades | `value`, `source` (`GASTRO_TARGET_FOOD_COST_PCT`, `GASTRO_TARGET_BEVERAGE_COST_PCT`, `setup`, `placeholder`). Null: no suggestion, the rate is named |
| `suggested_price_net` | money or null | Degrades | Cost per portion ÷ target |
| `vat` | object | Required when the block exists | `rate_pct` or null, `source` (`pos_product`, `accountant`, `not_stated`). Null rate: gross figures null |
| `suggested_price_gross_unrounded` | money or null | Degrades | |
| `rounding` | object or null | Degrades | `rule`, `source` (`GASTRO_MARGIN_RULES.rounding` or setup). Null: shown unrounded, rule named as missing |
| `suggested_price_gross` | money or null | Degrades | |
| `current_price` | object or null | Optional | `gross`, `net`, `source` (POS product or menu file), `as_of` |
| `current_cost_pct` | number or null | Optional | Cost per portion ÷ current net price |
| `contribution_margin_net` | object | Degrades | `at_current_price`, `at_suggested_price`, in Kč bez DPH |
| `price_state` | enum | Required | Always `suggested`. The record never sets a price; the manager changes it in the POS |

## Approval

`approval_state` (`draft` / `approved` / `rejected`), `approved_by` (asked,
else `not given`), `approved_at`. **Approved means the manager accepted the
yields, losses and placeholders as shown**, nothing more. The producer emits
`draft`. A consumer may use a draft record only where its own gate shows it
(event-quote at G3).

## Enums

- `price.basis`: `invoice` (named invoice, latest paid, with date), `stock_avg`
  (stock card average cost, labelled "průměrná skladová cena"),
  `supplier_bid` (only under `cost_scenario: supplier_bid`), `placeholder`
  (a value the user gave, labelled, blocks `firm`), `missing`
- `losses.stage`: `trim`, `cooking`, `portioning`, `other`
- `basis` on yields and losses: `measured`, `assumed`

## Worked example

```yaml
contract_version: 1
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
record_key: bistro-u-lipy_gulas-s-knedlikem_2026-12-19
recipe_id: "3f6c1d2e-8a40-4b7e-9c51-0d2a7e9b4f10"
recipe_name_verbatim: "Hovězí guláš s knedlíkem"
recipe_name_normalized: gulas-s-knedlikem
pos_product_verbatim: "Guláš s knedl."
recipe_source: hospodskej
recipe_source_ref: "get_recipe 3f6c1d2e (2026-12-19 10:02)"
recipe_updated_at: 2026-10-03T14:20:00+02:00
recipe_kind: sale
cost_category: food
category_basis: "kategorie receptury: Hlavní jídla"
cost_scenario: current
costed_at: 2026-12-19T10:06:00+01:00
data_as_of: { newest_invoice: 2026-12-11, stock_cards_read: 2026-12-19T10:04:00+01:00, recipe_version: 2026-10-03 }
batch_yield: { quantity: 10, unit: porce, basis: assumed, source: recipe, source_ref: "get_recipe output_quantity" }
portion: { quantity: 0.35, unit: kg, portions_per_batch: 10, basis: assumed, source: recipe, source_ref: "get_recipe" }
lines:
  - line_no: 1
    ingredient_verbatim: "Hovězí kližka"
    ingredient_normalized: hovezi-klizka
    stock_item_id: "a1d0c9f2-5b3e-4f61-8e2a-7c4b9d0e1f22"
    qty_in_recipe: { value: 2.000, unit: kg, qty_type: gross }
    losses:
      - { stage: trim, yield_factor: 0.92, basis: measured, source: venue_measurement, source_ref: "Nastavení podniku, ## Výtěžnosti, vážení 2026-11-04" }
    waste_factor: 1.0
    priced_qty: { value: 2.000, unit: kg }
    unit_conversion: null
    price: { value: 289.00, currency: CZK, vat_basis: net, per_unit: kg, basis: invoice, invoice: { invoice_id: "inv-7781", invoice_number_verbatim: "FV-2026-1187", supplier_verbatim: "Masna Novák s.r.o.", invoice_date: 2026-12-11 }, as_of: 2026-12-11, age_days: 8 }
    line_cost: { value: 578.00, currency: CZK, vat_basis: net }
    allergens: []
    allergens_known: true
    source_ref: "get_recipe řádek 1; get_invoice inv-7781 řádek 3"
  - line_no: 2
    ingredient_verbatim: "Cibule žlutá"
    ingredient_normalized: cibule-zluta
    stock_item_id: "b7e2f0a1-1c9d-4e3b-a6f5-2d8c0b4e9a31"
    qty_in_recipe: { value: 1.200, unit: kg, qty_type: gross }
    losses:
      - { stage: trim, yield_factor: 0.909, basis: assumed, source: recipe, source_ref: "waste_factor 1.10 na řádku receptury, tentýž údaj, počítá se jednou" }
    waste_factor: 1.10
    priced_qty: { value: 1.320, unit: kg }
    unit_conversion: null
    price: { value: 18.40, currency: CZK, vat_basis: net, per_unit: kg, basis: stock_avg, invoice: null, as_of: 2026-12-19, age_days: 0 }
    line_cost: { value: 24.29, currency: CZK, vat_basis: net }
    allergens: []
    allergens_known: true
    source_ref: "get_recipe řádek 2; get_stock_item b7e2f0a1 (faktura v list_invoices 1.-19. 12. nenalezena)"
  - line_no: 5
    ingredient_verbatim: "Knedlík houskový"
    ingredient_normalized: knedlik-houskovy
    stock_item_id: null
    qty_in_recipe: { value: 1.500, unit: kg, qty_type: gross }
    losses: []
    waste_factor: 1.0
    priced_qty: { value: 1.500, unit: kg }
    unit_conversion: null
    price: { value: 48.00, currency: CZK, vat_basis: net, per_unit: kg, basis: placeholder, invoice: null, as_of: 2026-12-19, age_days: 0 }
    line_cost: { value: 72.00, currency: CZK, vat_basis: net }
    allergens: []
    allergens_known: false
    source_ref: "cena od uživatele v chatu 19. 12., [CENA ODHADEM - knedlík nemá skladovou kartu]"
batch_cost_net: { value: 701.89, currency: CZK, vat_basis: net }
cost_per_portion_net: { value: 70.19, currency: CZK, vat_basis: net }
cost_per_portion_known_lines_net: { value: 62.99, currency: CZK, vat_basis: net }
lines_priced: "5 z 5 (1 odhadem)"
price_basis_counts: { invoice: 2, stock_avg: 2, placeholder: 1, missing: 0 }
oldest_price_date: 2026-11-20
firm: false
yield_basis_summary: "výtěžnost porce: předpokládaná (receptura); ztráty: změřená 1, předpokládaná 1"
allergens_union: []
allergens_complete: false
cross_check: { tool: estimate_recipe_cost, cost_per_portion: 66.40, has_missing_prices: true, note: "ceny ze skladového průměru, knedlík bez ceny" }
figures_ref: "kalkulace-receptury-gulas-s-knedlikem-2026-12-19.xlsx, list Výpočty"
target_pct: { value: 30, source: GASTRO_TARGET_FOOD_COST_PCT }
suggested_price_net: { value: 233.96, currency: CZK, vat_basis: net }
vat: { rate_pct: 12, source: "pos_product: Guláš s knedl. (export Dotykačka 2026-12-19); příklad, sazbu vždy číst ze zdroje" }
suggested_price_gross_unrounded: { value: 262.04, currency: CZK, vat_basis: gross }
rounding: { rule: "9", source: "GASTRO_MARGIN_RULES.rounding" }
suggested_price_gross: { value: 269.00, currency: CZK, vat_basis: gross }
current_price: { gross: 219.00, net: 195.54, source: "POS produkt Guláš s knedl.", as_of: 2026-12-19 }
current_cost_pct: 35.9
contribution_margin_net: { at_current_price: 125.35, at_suggested_price: 169.99, currency: CZK, vat_basis: net }
price_state: suggested
approval_state: draft
approved_by: not given
approved_at: null
```

Lines 3 and 4 (paprika at invoice price, sádlo at stock average) are omitted
above for length; the totals include them. `firm: false` because of line 5:
the suggested price is shown as orientační until the dumpling has a price
from an invoice or a stock card. `allergens_union: []` with
`allergens_complete: false` does not mean "bez alergenů": the dumpling has no
stock card, so its allergens are unknown to the
record and must be entered before any allergen list is printed.

## Consumer rules

- `firm: false` never prices a guest offer without the placeholder named on
  the internal sheet and the manager's yes at G3.
- `cost_per_portion_net: null` is not 0: the dish is costed as missing,
  listed, and (in menu engineering) not classified.
- `allergens_complete: false` reaches any guest-facing text only as "alergeny
  ověříme", never as a list that looks complete.
