# Contract: venue-dataset

One venue's operating data for one business-day window, read instead of the raw
sources. It changes only deliberately, with a version bump.

contract_version: 1

Producers and consumers: `README.md`. File:
`consolidate-output/venue-dataset-<venue_id>-<from>_<to>.xlsx`, one tab per entity
plus the housekeeping tabs; a re-run overwrites it (rule 9).

**A field is Required unless it is marked Degrades or Optional** (rule 2).

## Envelope

| Field | Type | Notes |
|---|---|---|
| `contract_version` | integer | `1` |
| `dataset_id` | string | `<venue_id>_<from>_<to>` |
| `venue_id`, `venue_name` | string | Rule 7 |
| `window.from`, `window.to` | date | Inclusive business days |
| `window.boundary` | `HH:MM` local | Degrades. From the venue setup. Null: rows in the ambiguous hours carry `business_day_ambiguous` and consumers say which |
| `window.timezone` | IANA zone | `Europe/Prague` unless the setup says otherwise |
| `window.narrowed` | object or null | `{from, to, reason}` when the user narrowed to the overlap; every total then carries this window |
| `generated_at` | timestamp with zone | |
| `sources[]` | list | Per source: `source_system`, `source_ref`, `as_of` (latest record), `covers` (from, to), `cadence` (`live` / `scheduled` / `manual`), `freshness` (`current` / `stale` / `partial` / `future_timestamp`), `missing_parts` |
| `tabs[]` | list | Every entity below with `state`: `present`, `empty` (source read, no rows) or `missing` (no source), plus `reason`. **A missing tab is never written as an empty one** |
| `pending_decisions` | integer | `_normalizations` rows still `draft`. Above zero: consumers label the affected figures `provisional` |
| `approval_state` | enum | `approved` when nothing is pending and every applied rule is on the venue's approved list; else `draft` |
| `approved_by`, `approved_at` | string, timestamp | Degrades. Set only if the whole dataset was approved; else `not given` |

## Columns every row carries

| Field | Type | Notes |
|---|---|---|
| `venue_id` | string | |
| `source_system` | enum | |
| `source_ref` | string | File and row (`uctenky.csv:418`) or tool and record (`get_closing c-8812`) |
| `as_of` | timestamp with zone, or date | When the source recorded it, not when it was read. A date-only source sets `as_of_precision: date`, never an invented time |
| `business_day` | date | Required on activity tabs: `sales_lines`, `payments`, `closings`, `cash_operations`, `stock_movements`, `write_offs`, `attendance` |
| `business_day_basis` | enum | Required with `business_day`: `boundary`, `closing_window`, `source_stated`, `ambiguous` |
| `join_status` | enum | A `proposed_normalization` row is **not joined** until approved |
| `mismatch_class` | enum or null | Degrades. Null when matched |
| `integrity_flags` | list or null | Degrades |
| `normalization_rule_ids` | list or null | Degrades. `_normalizations` rows that fired on its keys |
| `contradicted_by` | string or null | Degrades. On a `one_sided` row: the source and record showing the activity did happen |

## Join keys: normalised and verbatim (rule 3)

| Field (strings) | Missing behaviour | Notes |
|---|---|---|
| `product_key` / `product_verbatim` | Required on `sales_lines`; Degrades on `recipes` | `plu:<digits>` from the POS PLU or product id, else `name:<normalised name>`. Null on a recipe = linked to no POS product |
| `size_normalized` | Degrades | `0.5 l`, `250 g`. **A different size is a different product** |
| `stock_item_key` / `stock_item_verbatim` | Required on stock tabs; Degrades on `recipe_lines`, `invoice_lines` | Null = not in the stock catalogue |
| `supplier_key` / `supplier_verbatim` | Required on `suppliers`, `invoices` | `ico:<8 digits>`; without an IČO, `name:<letters and digits>` with `join_status: proposed_normalization` |
| `invoice_key` / `invoice_number_verbatim` | Required on `invoices`, `invoice_lines` | `<supplier_key>#<invoice number, trimmed, case-folded>` |
| `bill_key` / `bill_verbatim` | Required on `sales_lines`, `payments` | `<source_system>:<till_id>:<bill number>`; unique per till only |
| `closing_key` | Required on `closings`; Degrades on `cash_operations`, `payments` | As the source gives it |
| `staff_ref` | Optional | Pseudonymous id, for grouping by shift only. **Never a name, never a wage** |

## Quantities and money (rule 5)

| Field | Type | Notes |
|---|---|---|
| `qty` | decimal | Signed as the source signs it; a return or storno says so in `line_kind` |
| `uom` / `uom_verbatim` | string | Required with `qty`. Never inferred: `sud 50 l` becomes `l` only with a stated conversion |
| `amount_*` | decimal | As marked per entity; always with `currency` and `vat_basis` |
| `currency` | ISO 4217 | `CZK` |
| `vat_basis` | enum | `net`, `gross`, `unknown`. An `unknown` amount is never summed with a known one |
| `vat_rate` | decimal or null | Degrades. Only as the source states it |

## Entities

One row per key.

| Tab | Key | Fields |
|---|---|---|
| `business_days` | `business_day` | `sources_present`, `sources_missing`, `closings_count` (0 only when the closing source was read). Degrades: `opening_hours`; `revenue_gross_claimed`, `revenue_net_claimed`, `bills_claimed` (a summary's claim; null when absent, never 0) |
| `sales_lines` | `bill_key` + `line_no` | `sold_at`, `product_key`, `qty`, `uom`, `unit_price`, `amount_line`, `line_kind`, `till_id`. Degrades: `size_normalized`, `discount`. Optional: `staff_ref` |
| `payments` | `bill_key` + `payment_seq` | `method`, `method_verbatim`, `amount` (gross), `paid_at`, `origin` (`pos` / `terminal_settlement`). Degrades: `tip_amount` (null = not stated, not 0), `terminal_id`, `terminal_batch`. A split bill is several rows |
| `closings` | `closing_key` | `window_start`, `window_end`, `drawer_id`. Degrades: `cash_counted`, `cash_expected`, `difference`, `card_pos`, `card_terminal`, `vouchers`, `tips_cash`, `tips_card`. Optional: `closer_explanation` (closed set), `manager_note` |
| `cash_operations` | `operation_id` | `kind` (`payout` / `purchase` / `advance` / `deposit`), `amount` (always positive; direction is `kind`), `status` (`pending` / `approved` / `rejected`). Degrades: `closing_key`. Optional: `receipt_state` |
| `stock_items` | `stock_item_key` | `base_unit`. Degrades: `category`, `supplier_key`, `last_purchase_price`, `avg_purchase_price` (net). Optional: `is_stocked`, `created_at` |
| `stock_movements` | `movement_id` | `stock_item_key`, `movement_type`, `qty` (signed), `uom`, `occurred_at`. Degrades: `movement_ref` (for a POS deduction `order:<bill>:<product>`, the order line's product), `cost` (null when unknown, never 0), `review_status` |
| `write_offs` | `write_off_id` | `stock_item_key`, `qty`, `uom`, `reason`, `reason_verbatim` (no reason is `none`, a finding). Degrades: `cost`, `review_status` (rejected rows excluded from totals) |
| `invoices` | `invoice_key` | `supplier_key`, `document_kind`, `issue_date`. Degrades: `taxable_supply_date`, `amount_net`, `amount_gross` (never derived from one another without a stated rate), `duplicate_of`. Optional: `status_source` |
| `invoice_lines` | `invoice_key` + `line_no` | `line_text_verbatim`, `qty`, `pack_unit`, `line_kind`. Degrades: `stock_item_key`, `conversion_to_base`, `conversion_source` (`stock_item` / `invoice_line` / `approved_rule` / `none`), `unit_price`, `amount_line`, `vat_rate` |
| `recipes` | `recipe_id` | `name_verbatim`, `output_qty`, `output_unit`. Degrades: `product_key`. Optional: `status`, `effective_from` |
| `recipe_lines` | `recipe_id` + `line_no` | `stock_item_key`, `qty`, `unit` (independent of the stock unit). Degrades: `waste_factor` (a multiplier, `1.0` = no loss, never `1 + x`) |
| `shifts` | `shift_id` | `business_day`, `planned_start`, `planned_end`. Degrades: `role_or_station`. Optional: `staff_ref` |
| `attendance` | `attendance_id` | `clock_in`. Degrades: `clock_out` (null = still open, never 0 hours), `hours` (derived; null without `clock_out`), `shift_id`. Optional: `staff_ref` |
| `suppliers` | `supplier_key` | `names_verbatim` (every spelling seen). Degrades: `ico`; `delivery_days`, `order_cutoff`, `channel`, `contact_role` (from the venue setup) |

Housekeeping tabs: `_sources` (`sources[]` as rows), `_normalizations` (per rule:
`rule_id`, `class`, `from_verbatim`, `to_verbatim`, `rows_touched`, `approval_state`,
`approved_by`, `approved_at`), `_mismatches` (per unmatched record: class, evidence).

## Enums

```
source_system: hospodskej_connector, pos_export, terminal_settlement, accounting_export, invoice_document, count_sheet, closing_document, manual_entry, custom_connector
join_status: matched, normalized, proposed_normalization, unmatched, duplicate, one_sided
mismatch_class: window, name_drift, no_recipe, unit_no_conversion, supplier_drift, duplicate, vat_basis_mix, partial_source, orphan
integrity_flags: vat_basis_mixed, negative_not_return, outside_opening_hours, sale_before_product, future_timestamp, bill_total_mismatch, units_conflict, business_day_ambiguous, possibly_truncated
line_kind (sales): sale, void, return, discount, staff_meal, owner_use, voucher_sale
line_kind (invoice): goods, deposit, deposit_return, service, discount, fee
document_kind: invoice, credit_note, cash_receipt, delivery_note
method: cash, card, meal_voucher, voucher, bank_transfer, other
movement_type: receive, consume, waste, adjustment, inventory_count, transfer_in, transfer_out, prep_output
reason (write-off): spoiled, expired, broken, prep_loss, staff_meal, owner_use, tasting, returned_to_supplier, none
```

## What consumers may rely on

- With no bill-line source, `sales_lines` is `missing` and `business_days` carries
  `get_revenue`'s totals as claims.
- `deposit` and `deposit_return` lines never enter a food or beverage cost.
- **Not authoritative for** open bills during service or anything about pay.
