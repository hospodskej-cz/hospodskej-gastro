# Contract: venue-dataset

One venue's operating data for one business-day window, joined into a single
dataset: what the POS sold and how it was paid, what the closings and the
drawer say, what moved in and out of stock, what suppliers invoiced, what the
recipes say a sale should deduct, and who was scheduled and clocked in. It is
the plugin's stable interface. Every reporting and costing skill reads this
shape instead of going back to raw exports or connector calls, and
`custom-connector` maps every newly reached system onto it, so a new POS never
changes a downstream skill. It changes deliberately, with a version bump,
never incidentally.

contract_version: 1

| | |
|---|---|
| Producer | `data-consolidate` (joins, normalises, classifies); `custom-connector` (maps a new source onto these fields) |
| Consumers | `daily-closing`, `morning-report`, `stock-variance`, `reorder`, `recipe-costing`, `menu-engineering`, `event-inquiry-intake` and `event-quote` (comparable past events), `root-cause`; chains `morning-venue-pulse` and `event-inquiry-to-quote` |
| Form | One workbook per venue per window, one tab per entity plus `_sources`, `_normalizations`, `_mismatches`. XLSX is the v1 writer; the shape is the contract |
| File | `consolidate-output/venue-dataset-<venue_id>-<from>_<to>.xlsx`, overwritten by a re-run for the same venue and window (rule 9) |

## Envelope

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `dataset_id` | string | Required | `<venue_id>_<from>_<to>` |
| `venue_id`, `venue_name` | string | Required | Rule 7. One dataset never mixes venues; two venues are two datasets |
| `window.from`, `window.to` | date | Required | Inclusive business days |
| `window.boundary` | `HH:MM` local | Degrades | From the venue setup. Null: rows in the ambiguous hours carry `business_day_ambiguous` and every consumer says which sales sit there |
| `window.timezone` | IANA zone | Required | `Europe/Prague` unless the setup says otherwise |
| `window.narrowed` | object or null | Required | `{from, to, reason}` when the user chose "narrow to the overlap"; every total is then labelled with this window |
| `generated_at` | timestamp with zone | Required | |
| `sources[]` | list | Required | Per source: `source_system`, `source_ref`, `as_of` (latest record), `covers` (from, to), `cadence` (`live` / `scheduled` / `manual`), `freshness` (`current` / `stale` / `partial` / `future_timestamp`), `missing_parts` (`["terminál 2"]`) |
| `tabs[]` | list | Required | Every entity below with `state`: `present`, `empty` (source read, no rows in the window) or `missing` (no source), plus `reason`. **A missing tab is never written as an empty one**: empty reads as "nothing happened" |
| `pending_decisions` | integer | Required | `_normalizations` rows still `draft`. Above zero: consumers label the affected figures `provisional` |
| `approval_state` | enum | Required | `draft` while anything is pending; `approved` when every applied rule is on the venue's approved list and nothing is pending |
| `approved_by`, `approved_at` | string, timestamp | Degrades | On the envelope only if the user approved the dataset as a whole; else `not given`. Never inferred (rule 8) |

## Columns every row carries

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `venue_id` | string | Required | |
| `source_system` | enum | Required | See enums |
| `source_ref` | string | Required | File and row (`uctenky_2026-12-19.csv:418`) or tool and record (`get_closing c-8812`). Rule 6 |
| `as_of` | timestamp with zone, or date | Required | When the source recorded it, not when it was read. A date-only source sets `as_of_precision: date`; it never gets an invented time |
| `business_day` | date | Required on activity tabs | Activity tabs: `sales_lines`, `payments`, `closings`, `cash_operations`, `stock_movements`, `write_offs`, `attendance` |
| `business_day_basis` | enum | Required with `business_day` | `boundary`, `closing_window`, `source_stated`, `ambiguous` |
| `join_status` | enum | Required | A `proposed_normalization` row is **not joined** until approved |
| `mismatch_class` | enum or null | Degrades | Null when matched |
| `integrity_flags` | list or null | Degrades | Named failures; null when none |
| `normalization_rule_ids` | list or null | Degrades | Which `_normalizations` rows fired on this row's keys. This is the provenance of every normalised key |
| `contradicted_by` | string or null | Degrades | On a `one_sided` row only: the source and record showing the missing activity did happen |

## Join keys: normalised and verbatim (rule 3)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `product_key` / `product_verbatim` | string | Required on `sales_lines`; Degrades on `recipes` | `plu:<digits>` when the POS gives a PLU or product id, else `name:<normalised name>`. Null on a recipe = linked to no POS product |
| `size_normalized` | string or null | Degrades | `0.5 l`, `0.04 l`, `250 g`. **A different size is a different product**; size is never stripped to force a match |
| `stock_item_key` / `stock_item_verbatim` | string | Required on stock tabs; Degrades on `recipe_lines`, `invoice_lines` | Null on a line = not matched to the stock catalogue |
| `supplier_key` / `supplier_verbatim` | string | Required on `suppliers`, `invoices` | `ico:<8 digits>`. Without an IČO, `name:<letters and digits>` with `join_status: proposed_normalization` |
| `invoice_key` / `invoice_number_verbatim` | string | Required on `invoices`, `invoice_lines` | `<supplier_key>#<invoice number, trimmed, case-folded>` |
| `bill_key` / `bill_verbatim` | string | Required on `sales_lines`, `payments` | `<source_system>:<till_id>:<bill number>`. Bill numbers are unique per till only |
| `closing_key` | string | Required on `closings`; Degrades on `cash_operations`, `payments` | As the source gives it |
| `staff_ref` | string or null | Optional | Pseudonymous source id, for grouping by shift only. **Never a name in any output, never a wage** |

## Quantities and money (rule 5)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `qty` | decimal | Required where a quantity is reported | Signed as the source signs it; a return or storno says so in `line_kind` |
| `uom` / `uom_verbatim` | string | Required with `qty` | Never inferred. `sud 50 l` stays verbatim; normalised to `l` only with a stated conversion |
| `amount_*` | decimal | per field below | Every amount travels with `currency` and `vat_basis` |
| `currency` | ISO 4217 | Required with any amount | `CZK` |
| `vat_basis` | enum | Required with any amount | `net`, `gross`, `unknown`. An `unknown` amount is never summed with a known one |
| `vat_rate` | decimal or null | Degrades | Only as the source states it (POS product setup, invoice line). Never from memory |

## Entities

| Tab | Grain | Key | Fields (missing behaviour) |
|---|---|---|---|
| `business_days` | one per business day | `business_day` | `opening_hours` (Degrades), `revenue_gross_claimed`, `revenue_net_claimed`, `bills_claimed` (Degrades: the connector's or POS summary's figure, labelled as a claim, null when absent, never 0), `sources_present`, `sources_missing` (Required), `closings_count` (Required, may be 0 only when the closing source was read) |
| `sales_lines` | one per bill line | `bill_key` + `line_no` | `sold_at` (Required), `product_key`, `size_normalized`, `qty`, `uom`, `unit_price`, `amount_line` (Required), `discount` (Degrades), `line_kind` (Required), `till_id` (Required), `staff_ref` (Optional) |
| `payments` | one per payment on a bill | `bill_key` + `payment_seq` | `method`, `method_verbatim`, `amount` (gross), `paid_at` (Required); `tip_amount` (Degrades: null = not stated, not 0), `terminal_id`, `terminal_batch` (Degrades), `origin` (`pos` / `terminal_settlement`). A split bill is several rows, not a duplicate |
| `closings` | one per closing | `closing_key` | `window_start`, `window_end`, `drawer_id` (Required); `cash_counted`, `cash_expected`, `difference`, `card_pos`, `card_terminal`, `vouchers`, `tips_cash`, `tips_card` (Degrades each); `closer_explanation` (Optional, closed set), `manager_note` (Optional, context, never an error) |
| `cash_operations` | one per operation | `operation_id` | `kind` (`payout` / `purchase` / `advance` / `deposit`), `amount` (always positive; direction is `kind`), `status` (`pending` / `approved` / `rejected`; rejected is not in expected cash), `closing_key` (Degrades), `receipt_state` (Optional) |
| `stock_items` | one per stock item | `stock_item_key` | `base_unit` (Required), `category`, `supplier_key`, `last_purchase_price`, `avg_purchase_price` (net; Degrades), `is_stocked`, `created_at` (Optional) |
| `stock_movements` | one per movement | `movement_id` | `stock_item_key`, `movement_type`, `qty` (signed), `uom`, `occurred_at` (Required); `movement_ref` (Degrades: for a POS deduction `order:<bill>:<product>`, the order line's product); `cost` (Degrades: null when it cannot be valued, never 0); `review_status` (Degrades) |
| `write_offs` | one per write-off | `write_off_id` | `stock_item_key`, `qty`, `uom`, `reason`, `reason_verbatim` (Required; no reason is the value `none`, a finding); `cost` (Degrades); `review_status` (rejected rows excluded from totals) |
| `invoices` | one per document | `invoice_key` | `supplier_key`, `document_kind`, `issue_date` (Required); `taxable_supply_date` (Degrades), `amount_net`, `amount_gross` (Degrades each, never derived from one another without a stated rate), `duplicate_of` (Degrades), `status_source` (Optional) |
| `invoice_lines` | one per line | `invoice_key` + `line_no` | `line_text_verbatim`, `qty`, `pack_unit`, `line_kind` (Required); `stock_item_key`, `conversion_to_base`, `conversion_source` (Degrades: `stock_item` / `invoice_line` / `approved_rule` / `none`), `unit_price`, `amount_line`, `vat_rate` (Degrades) |
| `recipes` | one per recipe | `recipe_id` | `name_verbatim`, `output_qty`, `output_unit` (Required); `product_key` (Degrades), `status`, `effective_from` (Optional) |
| `recipe_lines` | one per ingredient | `recipe_id` + `line_no` | `stock_item_key`, `qty`, `unit` (Required; the unit is independent of the stock unit); `waste_factor` (Degrades; a multiplier, `1.0` = no loss, never `1 + x`) |
| `shifts` | one per planned shift | `shift_id` | `business_day`, `planned_start`, `planned_end` (Required); `role_or_station` (Degrades), `staff_ref` (Optional) |
| `attendance` | one per clock-in | `attendance_id` | `clock_in` (Required); `clock_out` (Degrades: null = still open, never 0 hours), `hours` (derived; null without `clock_out`), `shift_id` (Degrades), `staff_ref` (Optional) |
| `suppliers` | one per supplier | `supplier_key` | `ico` (Degrades), `names_verbatim` (Required, every spelling seen); `delivery_days`, `order_cutoff`, `channel`, `contact_role` (Degrades, from the venue setup) |

Housekeeping tabs: `_sources` (the envelope's `sources[]` as rows), `_normalizations`
(one row per rule: `rule_id`, `class`, `from_verbatim`, `to_verbatim`, `rows_touched`,
`approval_state`, `approved_by`, `approved_at`), `_mismatches` (one row per unmatched
record with its class and the evidence).

## Enums

- `source_system`: `hospodskej_connector`, `pos_export`, `terminal_settlement`, `accounting_export`, `invoice_document`, `count_sheet`, `closing_document`, `manual_entry`, `custom_connector`
- `join_status`: `matched`, `normalized`, `proposed_normalization`, `unmatched`, `duplicate`, `one_sided`
- `mismatch_class`: `window`, `name_drift`, `no_recipe`, `unit_no_conversion`, `supplier_drift`, `duplicate`, `vat_basis_mix`, `partial_source`, `orphan`
- `integrity_flags`: `vat_basis_mixed`, `negative_not_return`, `outside_opening_hours`, `sale_before_product`, `future_timestamp`, `bill_total_mismatch`, `units_conflict`, `business_day_ambiguous`, `possibly_truncated`
- `line_kind` (sales): `sale`, `void`, `return`, `discount`, `staff_meal`, `owner_use`, `voucher_sale`
- `line_kind` (invoice): `goods`, `deposit`, `deposit_return`, `service`, `discount`, `fee`
- `document_kind`: `invoice`, `credit_note`, `cash_receipt`, `delivery_note`
- `method`: `cash`, `card`, `meal_voucher`, `voucher`, `bank_transfer`, `other`
- `movement_type`: `receive`, `consume`, `waste`, `adjustment`, `inventory_count`, `transfer_in`, `transfer_out`, `prep_output`
- `reason` (write-off): `spoiled`, `expired`, `broken`, `prep_loss`, `staff_meal`, `owner_use`, `tasting`, `returned_to_supplier`, `none`

## What consumers may rely on

- **The connector has no bill-line tool.** `sales_lines` come from a POS export or a
  custom connector; from the Hospodskej connector alone that tab is `missing`, and
  `business_days` carries `get_revenue`'s totals as claims.
- **A total from a summary is a claim.** Where line data exists, consumers compute from
  it and report a disagreement with the claim as a finding.
- **Deposits are not cost of goods.** `invoice_lines` with `line_kind: deposit` or
  `deposit_return` never enter a food or beverage cost.
- **Vouchers sold are not revenue; vouchers redeemed are a payment method.**
- **Not authoritative for** open bills during service (this is a closed-window
  snapshot), the value as printed (read the `*_verbatim` column), or anything about pay.

## Worked example

```yaml
contract_version: 1
dataset_id: bistro-u-lipy_2026-12-18_2026-12-19
venue_id: bistro-u-lipy
venue_name: Bistro U Lípy
window: {from: 2026-12-18, to: 2026-12-19, boundary: "04:00", timezone: Europe/Prague, narrowed: null}
generated_at: 2026-12-20T09:14:00+01:00
sources:
  - {source_system: pos_export, source_ref: uctenky_2026-12-19.csv, as_of: 2026-12-20T01:38:00+01:00,
     covers: [2026-12-18, 2026-12-19], cadence: scheduled, freshness: current, missing_parts: []}
  - {source_system: hospodskej_connector, source_ref: "list_closings, list_stock_movements, list_invoices",
     as_of: 2026-12-20T01:52:00+01:00, covers: [2026-12-18, 2026-12-19], cadence: live, freshness: current}
  - {source_system: terminal_settlement, source_ref: csob_vypis_2026-12-19.csv, as_of: 2026-12-19T23:59:00+01:00,
     covers: [2026-12-18, 2026-12-19], cadence: manual, freshness: partial, missing_parts: ["po 23:59 19. 12."]}
tabs:
  - {name: sales_lines, state: present}
  - {name: attendance, state: missing, reason: "docházka není v exportu ani v konektoru pro tento běh"}
pending_decisions: 1
approval_state: draft
approved_by: not given

sales_lines:
  - {bill_key: "pos_export:1:4512", bill_verbatim: "4512", line_no: 2, sold_at: 2026-12-19T01:12:00+01:00,
     business_day: 2026-12-18, business_day_basis: boundary, product_key: "plu:0107",
     product_verbatim: "Pilsner 0,5", size_normalized: "0.5 l", qty: 2, uom: ks, unit_price: 65.00,
     amount_line: 130.00, currency: CZK, vat_basis: gross, vat_rate: null, line_kind: sale,
     till_id: "1", join_status: proposed_normalization, mismatch_class: name_drift,
     normalization_rule_ids: [n-03], source_ref: "uctenky_2026-12-19.csv:418"}
  - {bill_key: "pos_export:1:4530", line_no: 1, product_key: "name:aperol spritz", product_verbatim: "Aperol Spritz",
     qty: 1, uom: ks, amount_line: 145.00, currency: CZK, vat_basis: gross, line_kind: sale,
     business_day: 2026-12-19, business_day_basis: boundary, join_status: unmatched, mismatch_class: no_recipe,
     source_ref: "uctenky_2026-12-19.csv:502"}
payments:
  - {bill_key: "pos_export:1:4512", payment_seq: 1, method: card, method_verbatim: "Karta", amount: 200.00,
     currency: CZK, vat_basis: gross, tip_amount: 20.00, terminal_id: "T1", origin: pos}
  - {bill_key: "pos_export:1:4512", payment_seq: 2, method: meal_voucher, method_verbatim: "Stravenka", amount: 110.00,
     currency: CZK, vat_basis: gross, tip_amount: null, origin: pos}
closings:
  - {closing_key: c-8812, window_start: 2026-12-18T10:02:00+01:00, window_end: 2026-12-19T01:47:00+01:00,
     business_day: 2026-12-18, business_day_basis: closing_window, drawer_id: "bar", cash_counted: 18420.00,
     cash_expected: 18760.00, difference: -340.00, currency: CZK, vat_basis: gross,
     manager_note: "spropitné vybráno z kasy", source_ref: "get_closing c-8812"}
stock_movements:
  - {movement_id: m-55120, stock_item_key: "si-pilsner-sud-50", stock_item_verbatim: "Pilsner Urquell sud 50 l",
     movement_type: consume, qty: -1.0, uom: l, movement_ref: "order:4512:Pilsner 0,5",
     occurred_at: 2026-12-19T01:12:30+01:00, business_day: 2026-12-18, business_day_basis: boundary,
     cost: null, source_ref: "list_stock_movements"}
invoice_lines:
  - {invoice_key: "ico:12345678#fv-2026-1187", line_no: 3, line_text_verbatim: "Záloha sud 50 l",
     qty: 2, pack_unit: ks, line_kind: deposit, amount_line: 2400.00, currency: CZK, vat_basis: net,
     stock_item_key: null, conversion_source: none, join_status: one_sided}
_normalizations:
  - {rule_id: n-03, class: name_drift, from_verbatim: "Pilsner 0,5", to_verbatim: "Plzeň 12° 0,5 l",
     rows_touched: 214, approval_state: draft, approved_by: not given, approved_at: null}
```

The example shows the rules at work: the 01:12 sale belongs to Friday's business
day because the boundary is 04:00; the split bill is two payment rows; the stravenka
carries no tip because none was stated (null, not 0); "Pilsner 0,5" waits for a yes
before it joins the recipe; "Aperol Spritz" sold with no recipe, so nothing was
deducted; the keg deposit stays out of cost; attendance is missing, not empty.
