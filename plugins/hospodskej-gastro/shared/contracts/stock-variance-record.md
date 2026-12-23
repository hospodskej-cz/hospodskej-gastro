# Contract: stock variance record

The result of comparing one stock count with theoretical stock for one venue:
which windows were compared, which structural faults were found first, and
per item the expected and counted quantity, the variance valued twice (at
sale price with VAT, as Hospodskej's zrcadlo does, and at cost without VAT,
labelled) and its ranked causes with evidence for and against. The two
valuations are never added into one "loss". No cause is ever theft and no
person is named; concentration is recorded by count window, station or shift.

`contract_version: 1`

**Producer:** `stock-variance`.
**Consumers:** `morning-report` (exception lines, `stock_variance_ref` on the
day record), `root-cause` (when a variance becomes an incident).
**Stored as:** `report-output/records/stock-variance-<venue_id>-<YYYY-MM-DD>.json`,
keyed by `record_key`; a re-run for the same count overwrites.

## Record

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `record_key` | string | Required | `<venue_id>_<YYYY-MM-DD>_<count_ref_normalized>` |
| `venue_id` | string | Required | Normalised (rule 7) |
| `venue_name_verbatim` | string | Required | |
| `count_ref_verbatim` | string | Required | Inventura id, zrcadlo name, or the sheet's file name |
| `count_ref_normalized` | string | Required | |
| `count_kind` | enum `full` / `spot` / `sheet` | Required | `full` = inventura (sets book stock), `spot` = zrcadlo, `sheet` = the venue's own count |
| `counted_at` | timestamp with zone | Required | The count's end; per-item times live on the items |
| `run_timestamp` | timestamp with zone | Required | |
| `sales_synced_to` | timestamp with zone or null | Degrades | Last POS sale the ledger knew at run time |
| `windows_aligned` | boolean | Required | False blocks every affected item's variance |
| `alignment_choice` | enum `aligned` / `narrowed` / `waited` / `not_aligned` | Required | `not_aligned` only with the reason in `gaps` |
| `gaps` | list of strings (Czech) | Required | Missing sources and what they leave unmeasured |
| `structural_findings` | object, below | Required | Written before any item |
| `items` | list of item objects | Required | Every counted item, evaluated or not |
| `totals` | object, below | Required | |
| `concentration_note_cs` | string or null | Optional | Window, station or shift only; ends with the in-person review line |
| `fixes_handed_over` | list of `{what_cs, where_in_app_cs, items}` | Optional | Never applied |
| `provenance` | list of strings | Required | Tool calls with arguments, files with rows (rule 6) |
| `approval_state` | enum `draft` / `approved` / `rejected` | Required | |
| `approved_by` | string | Required | Asked, never inferred; else `not given` |
| `approved_at` | timestamp with zone or null | Optional | |

## Structural findings

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `products_without_recipe` | list of `{product_verbatim, product_normalized, units_sold, items_affected}` | Degrades | Empty only when every product sold in the window has a recipe or link; null if not checked |
| `unit_issues` | list of `{item_id_normalized, issue_cs}` | Degrades | |
| `unbaselined_items` | list of item ids | Degrades | Never received or counted before |
| `mixed_packaging_items` | list of item ids | Degrades | Two packagings on one item |

## Item

Quantities in the item's base unit (`unit`, rule 5); money in CZK with the
basis in the field name.

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `item_id_normalized` | string | Required | |
| `item_name_verbatim` | string | Required | As the stock list or sheet writes it |
| `unit` | string | Required | `l`, `kg`, `ks`, ... |
| `opening_qty` / `opening_at` | number, timestamp with zone, or null | Degrades | The item's previous physical count; null = `initial_state` |
| `received_qty` | number | Degrades | Receipts, transfers in, prep output |
| `issued_qty` | number | Degrades | Write-offs, transfers out, prep consumption |
| `pos_sold_qty` | number or null | Degrades | POS deductions through recipes, incl. booked keg yield loss |
| `expected_qty` | number or null | Degrades | opening + received − issued − POS sold |
| `counted_qty` | number or null | Degrades | |
| `variance_qty` | number or null | Degrades | counted − expected; negative = manko |
| `variance_pct` | number or null | Degrades | Against `expected_qty` |
| `sale_price_unit_gross` | number or null | Degrades | Kč s DPH per unit |
| `sale_price_source` | enum `manual` / `realised` / `button` / `recipe` or null | Degrades | Hospodskej's zrcadlo order |
| `variance_value_sale_gross` | number or null | Degrades | Null shown as *"nelze ocenit"* |
| `cost_unit_net` | number or null | Degrades | Kč bez DPH per unit |
| `cost_source` | enum `batch` / `average` / `last_purchase` or null | Degrades | |
| `variance_value_cost_net` | number or null | Degrades | Labelled *"odhad"* |
| `status` | enum `evaluated` / `not_evaluable` / `initial_state` / `recheck_count` | Required | |
| `significant` | boolean | Required | |
| `significance_reason` | enum `over_tolerance` / `recurring` / `outlier_10x` or null | Degrades | |
| `causes` | list of cause objects | Required when significant | Ranked |
| `remainder_qty` | number or null | Degrades | What confirmed causes do not explain; never called the explanation |

## Cause

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `rank` | integer | Required | |
| `code` | enum, below | Required | |
| `direction` | enum `M` / `P` | Required | Manko / přebytek |
| `confirmed` | boolean | Required | True only when a record shows it (sales of a product without recipe, a missing invoice) |
| `explains_qty` | number or null | Degrades | How much of the variance it accounts for; confirmed causes are subtracted, candidates are not |
| `evidence_for_cs` | string | Required | |
| `evidence_against_cs` | string | Required | `"nic"` when none was found |
| `cheapest_check_cs` | string | Required | |

## Totals

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `items_counted` / `items_in_agreement` | integer | Required | |
| `manko_sale_gross` / `prebytek_sale_gross` | number or null | Degrades | Totalled separately, never netted |
| `manko_cost_net` / `prebytek_cost_net` | number or null | Degrades | Labelled *"odhad"*; never added to the sale figures |
| `unpriced_items` | integer | Required | |
| `tolerance` | `{pct, czk, source}` | Required | `source`: `venue` / `default` (2 % and 50 Kč, both must be exceeded) |

## Enums

**`code`**: `no_recipe`, `wrong_mapping`, `unit_conversion`,
`invoice_missing`, `invoice_duplicate`, `credit_note_missing`,
`write_off_unrecorded`, `staff_or_owner_use_unrecorded`,
`recipe_quantity_wrong`, `over_portioning`, `keg_yield`, `count_error`,
`mixed_packaging`, `transfer_unrecorded`, `prep_unrecorded`, `timing`,
`sale_deducted_twice`. Never a code for theft.
