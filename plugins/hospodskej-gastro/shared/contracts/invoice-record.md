# invoice-record

One supplier document read line by line: who sold what, in which pack, at what
price per base unit, which stock item it is, what the checks found, and what a
person still has to do. It never claims anything reached stock: receiving stays
the manager's action in the Hospodskej app or the venue's own stock system.

`contract_version: 1`

| | |
|---|---|
| Producer | `invoice-intake` |
| Consumers | `stock-variance` (purchases in the window), `recipe-costing` (prices actually paid), `reorder` (pack sizes, last price, ordered vs delivered), `supplier-sourcing` (incumbent baseline, internal only) |
| Key | `record_key` = `<venue_id>/<supplier.key>/<invoice_number_normalized>/<document_type>`. A re-run overwrites it (rule 9) |

## Header fields

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id`, `venue_name` | string | Required | Rule 7. One record, one venue |
| `record_key` | string | Required | As above |
| `document_type` | enum | Required | See enums |
| `source.kind` | enum | Required | See enums |
| `source.ref` | string | Required | File name, `email "<subject>" <date>`, or `get_invoice <id>` |
| `source.pages` | integer or null | Degrades | Pages read. A two-page invoice is one record |
| `source.read_at` | timestamp with zone | Required | When this record was written |
| `source.ocr_confidence` | number or null | Optional | Only when Hospodskej returned one |
| `source.truncated` | boolean | Required | Hospodskej `ocr_truncated`, or a photo cut off at the edge: the line list may be incomplete |
| `supplier.name_verbatim` | string or null | Required | As printed |
| `supplier.key` | string | Required | Casefolded letters and digits only, legal form dropped: `DOBRO, spol. s r. o.` and `DOBRO s.r.o.` are one supplier, `Řeznictví Horák s.r.o.` is `řeznictvíhorák`. `neuvedeno` when no name is legible |
| `supplier.ico` | string or null | Degrades | 8 digits as printed. Null: the duplicate check falls back to `supplier.key` and says so |
| `supplier.dic` | string or null | Optional | |
| `supplier.supplier_id` | string or null | Optional | Hospodskej supplier id or the setup's name for it |
| `supplier.in_supplier_list` | boolean or null | Degrades | Null when neither `list_suppliers` nor the setup list was available |
| `invoice_number_verbatim` | string or null | Required | Null only for a cash receipt with no number; the duplicate check then runs on total + date |
| `invoice_number_normalized` | string or null | Required | Trimmed, inner spaces removed |
| `issue_date` | date or null | Required | Datum vystavení |
| `tax_point_date` | date or null | Degrades | DUZP |
| `due_date` | date or null | Optional | |
| `delivery_date` | date or null | Degrades | From the delivery note or the invoice. Drives the double-receipt check |
| `order_ref`, `delivery_note_ref` | string or null | Optional | As printed, or the `reorder` order snapshot this delivery answers |
| `original_document_ref` | object or null | Required for `credit_note` | `{number_verbatim, record_key, found}`. `found: false` when the original is not in the records searched |
| `currency` | string | Required | ISO code as printed. Never converted |
| `totals.net`, `totals.vat`, `totals.gross`, `totals.rounding` | money or null | Required | Each `{amount, currency}`; null when the document does not print it. `rounding` is the zaokrouhlení line, never folded into goods |
| `vat_breakdown` | list | Degrades | `{rate_pct_as_printed, base_net, vat, source_ref}` per rate. A rate is never filled from memory |
| `lines` | list | Required | Goods lines, below |
| `non_goods_lines` | list | Required | May be empty. `{kind, description_verbatim, quantity, unit_verbatim, amount, basis, vat_rate_pct_as_printed, source_ref}` |
| `deposits` | list | Optional | Per packaging type: `{packaging, issued, returned, net_amount, balance_known}` |
| `checks` | list | Required | One entry per check in `skills/invoice-intake/reference/invoice-checks.md`: `{check, result, detail, evidence}` |
| `quality_remarks` | list | Degrades | `{kind, text_verbatim, source_ref}`. For chilled or frozen goods with no remark: one entry `kind: temperature_not_recorded` |
| `summary_cs` | string | Required | The Czech one-line summary shown to the user |
| `hand_over` | list | Required | Ordered steps for a person: `{step, line_no, action, where}` |
| `hospodskej` | object or null | Optional | As read: `{invoice_id, status, received, approved_without_stock, unmatched_count}`. Null in file mode |
| `stock_written` | boolean | Required | Always `false` |
| `approval_state` | enum | Required | `draft` until the manager confirmed the proposed mappings; `approved` after; `rejected` if they discarded the reading |
| `approved_by` | string | Required | Asked, never inferred; `not given` otherwise |
| `approved_at` | timestamp with zone or null | Required | |

## Line fields

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `line_no` | integer | Required | Order on the document |
| `source_ref` | string | Required | `faktura-horak-1187.pdf, s. 1, ř. 4`, `ISDOC InvoiceLine 4`, or `get_invoice <id>, řádek 4` |
| `description_verbatim` | string | Required | Exactly as printed |
| `supplier_item_code` | string or null | Degrades | The supplier's article number |
| `barcode` | string or null | Optional | EAN if printed |
| `quantity` | number or null | Required | As printed. Null when unreadable, and listed in `unreadable` |
| `unit_verbatim` | string or null | Required | `KRT`, `bal`, `KEG 50L`, `kg` |
| `unit_price` | number or null | Degrades | As printed |
| `unit_price_basis` | `net` / `gross` / null | Required when `unit_price` is set | From the column header, never assumed |
| `line_total` | number or null | Required | With `line_total_basis` |
| `line_total_basis` | `net` / `gross` / null | Required when `line_total` is set | |
| `vat_rate_pct_as_printed` | number or null | Degrades | Null: flag `vat_rate_missing` |
| `item_id`, `item_name` | string or null | Degrades | The stock item. Null when unmatched |
| `match_method` | enum | Required | See enums |
| `match_state` | enum | Required | See enums |
| `match_reason` | string | Required | Czech, e.g. `kód 2104 uložen u položky`, `shoda názvu, navrženo` |
| `conversion_factor` | number or null | Degrades | Base units per invoice unit |
| `conversion_source` | enum | Required | See enums. `none` means no base quantity and no price per base unit |
| `base_quantity`, `base_unit` | number, string or null | Degrades | Null when `conversion_source: none` |
| `price_per_base_unit_net` | number or null | Degrades | Net line total ÷ `base_quantity`, computed in code |
| `last_paid` | object or null | Degrades | `{price_per_base_unit_net, date, record_key_or_invoice_id, same_supplier}`. Null: `bez předchozího nákupu` |
| `price_change` | object or null | Degrades | `{pct, czk_per_base_unit, czk_on_this_invoice}`, computed |
| `flags` | list of enum | Required | Empty when nothing applies |
| `unreadable` | list of field names | Required | Empty when every field was read |

## Enums

- `document_type`: `invoice`, `credit_note` (dobropis, opravný daňový doklad),
  `cash_receipt` (hotovostní nákup), `proforma` (zálohová faktura: no goods, no
  stock), `delivery_note` (dodací list: quantities, often no prices).
- `source.kind`: `hospodskej`, `pdf_text`, `pdf_scan`, `isdoc`, `photo`, `email_body`.
- `match_method`: `supplier_code`, `barcode`, `approved_mapping`,
  `name_proposed`, `manual`, `none`. Hospodskej's `matched_via` maps as
  `barcode` → `barcode`, `alias` → `approved_mapping`, `ai` and `name` →
  `name_proposed`, `manual` → `manual`.
- `match_state`: `confirmed` (code, approved mapping, a person's match, or any
  matched line on an invoice a person already received), `proposed`,
  `unmatched`, `new_item_proposed`.
- `conversion_source`: `units_convert` (g↔kg, ml↔l), `manual`,
  `saved_mapping`, `line_text`, `item_pack`, `none`.
- `flags`: `price_up`, `price_down`, `unit_mismatch`, `new_item`,
  `qty_vs_order`, `qty_vs_delivery_note`, `substitution`, `arithmetic`,
  `vat_rate_missing`, `double_receipt_risk`, `unreadable`.
- `non_goods_lines[].kind`: `deposit`, `deposit_return`, `freight`, `rounding`, `fee`, `other`.
- `checks[].check`: `duplicate`, `price_change`, `quantity_vs_order`,
  `vat_arithmetic`, `credit_note_link`, `deposits_separated`,
  `quality_remarks`, `future_date`, `supplier_known`, `double_receipt`.
- `checks[].result`: `ok`, `flag`, `cannot_check` (with the reason),
  `not_applicable`. A check that did not run is never `ok`.

## For consumers

| Situation | What the consumer does |
|---|---|
| `match_state: proposed` | `stock-variance` and `recipe-costing` may use the line, labelled *nepotvrzené párování* |
| `conversion_source: none` | No base quantity: the line is left out of purchases-in-window and price per unit, and the exclusion is stated with its Kč value |
| `hospodskej.received: false` | Not in book stock yet. `stock-variance` lists it as a purchase not received, not as a missing purchase |
| `document_type: proforma` | Never a purchase. Wait for the final invoice |
| `currency` not `CZK` | Never mixed into Kč figures; shown separately |
