# Recipe cost

What one portion of one dish or drink costs the venue, line by line, at prices
the venue actually paid, with every yield and loss tagged by where it came
from, and optionally a suggested selling price. It says how firm it is in
fields a consumer reads, not only in prose.

`contract_version: 1`

**Producer:** `recipe-costing`. **Consumers:** `event-quote`,
`menu-engineering`. The rules of [README.md](README.md) apply.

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
| `data_as_of` | object | Required | `newest_invoice` (date read), `stock_cards_read` (time), `recipe_version` |

## Yield and portion

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `batch_yield` | object | Required | `quantity`, `unit`, `basis` (`measured` / `assumed`), `source` (`recipe` / `venue_measurement` / `user`), `source_ref`. In Hospodskej this is the recipe's `output_quantity` |
| `portion` | object | Required | `quantity`, `unit`, `portions_per_batch`, `basis`, `source`, `source_ref` |

**There is no yield without a source.** A yield the recipe, the venue's own
weighing or the user did not give is not written; the record stops at the
batch cost and says which yield is missing.

## Lines

Each entry of the list `lines`:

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

`money` is `value`, `currency: CZK`, `vat_basis`.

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
| `target_pct` | object or null | Degrades | `value`, `source` (`target_food_cost_pct`, `target_beverage_cost_pct`, `setup`, `placeholder`). Null: no suggestion, the rate is named |
| `suggested_price_net` | money or null | Degrades | Cost per portion ÷ target |
| `vat` | object | Required when the block exists | `rate_pct` or null, `source` (`pos_product`, `accountant`, `not_stated`). Null rate: gross figures null |
| `suggested_price_gross_unrounded` | money or null | Degrades | |
| `rounding` | object or null | Degrades | `rule`, `source` (`margin_rules.rounding` or setup). Null: shown unrounded, rule named as missing |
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

## Consumer rules

- `firm: false` never prices a guest offer without the placeholder named on
  the internal sheet and the manager's yes at G3.
- `cost_per_portion_net: null` is not 0: the dish is costed as missing,
  listed, and (in menu engineering) not classified.
- `allergens_complete: false` reaches any guest-facing text only as "alergeny
  ověříme", never as a list that looks complete.
