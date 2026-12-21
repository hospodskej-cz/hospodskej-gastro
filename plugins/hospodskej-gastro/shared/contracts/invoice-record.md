# invoice-record

One supplier document (an invoice, a credit note, a cash-purchase receipt, a
delivery note) read line by line into the shape every purchasing and costing
skill uses: who sold what, in which pack, at what price per base unit, which
stock item it is, what the checks found, and what a person still has to do.
It never claims anything reached stock. `invoice-intake` writes nothing, so
`stock_written` is always `false`; receiving stays the manager's action in the
Hospodskej app or the venue's own stock system.

`contract_version: 1`

| | |
|---|---|
| Producer | `invoice-intake` |
| Consumers | `stock-variance` (purchases in the window), `recipe-costing` (prices actually paid), `reorder` (pack sizes, last price, ordered vs delivered), `supplier-sourcing` (incumbent baseline, internal only) |
| Key | `record_key` = `<venue_id>/<supplier.key>/<invoice_number_normalized>/<document_type>`. A re-run overwrites the record with the same key (rule 9) |

## Header fields

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id`, `venue_name` | string | Required | Rule 7. One record, one venue |
| `record_key` | string | Required | See Key above |
| `document_type` | enum | Required | See enums |
| `source.kind` | enum | Required | See enums |
| `source.ref` | string | Required | File name, `email "<subject>" <date>`, or `get_invoice <id>` |
| `source.pages` | integer or null | Degrades | Pages read. A two-page invoice is one record |
| `source.read_at` | timestamp with zone | Required | When this record was written |
| `source.ocr_confidence` | number or null | Optional | Only when Hospodskej returned one |
| `source.truncated` | boolean | Required | Hospodskej `ocr_truncated`, or a photo cut off at the edge. `true` means the line list may be incomplete |
| `supplier.name_verbatim` | string or null | Required | As printed |
| `supplier.key` | string | Required | Casefolded letters and digits only, legal form dropped: `DOBRO, spol. s r. o.` and `DOBRO s.r.o.` are one supplier (the rule Hospodskej uses). `neuvedeno` when no name is legible |
| `supplier.ico` | string or null | Degrades | 8 digits as printed. Null: the duplicate check falls back to `supplier.key` and says so |
| `supplier.dic` | string or null | Optional | |
| `supplier.supplier_id` | string or null | Optional | Hospodskej supplier id or the setup's name for it |
| `supplier.in_supplier_list` | boolean or null | Degrades | Null when neither `list_suppliers` nor the setup list was available |
| `invoice_number_verbatim` | string or null | Required | Null only for a cash receipt with no number, and then the duplicate check runs on total + date |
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

## Worked example

Fictional supplier and figures. Bistro U Lípy, a meat invoice forwarded by
e-mail as a PDF; the venue uses Hospodskej but has not scanned it yet.

```yaml
contract_version: 1
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
record_key: bistro-u-lipy/řeznictvíhorák/FV-2026-1187/invoice
document_type: invoice
source:
  kind: pdf_text
  ref: "faktura-horak-1187.pdf (e-mail \"Faktura FV-2026-1187\" 18. 12. 2026)"
  pages: 1
  read_at: 2026-12-20T09:42:00+01:00
  ocr_confidence: null
  truncated: false
supplier:
  name_verbatim: "Řeznictví Horák s.r.o."
  key: řeznictvíhorák
  ico: "12345678"
  dic: "CZ12345678"
  supplier_id: "Řeznictví Horák"
  in_supplier_list: true
invoice_number_verbatim: "FV-2026-1187"
invoice_number_normalized: "FV-2026-1187"
issue_date: 2026-12-18
tax_point_date: 2026-12-18
due_date: 2027-01-01
delivery_date: 2026-12-18
order_ref: null
delivery_note_ref: null
original_document_ref: null
currency: CZK
totals:
  net: { amount: 7062.60, currency: CZK }
  vat: { amount: 775.51, currency: CZK }
  gross: { amount: 7838.00, currency: CZK }
  rounding: { amount: -0.11, currency: CZK }
vat_breakdown:
  - { rate_pct_as_printed: 12, base_net: 6462.60, vat: 775.51, source_ref: "s. 1, rekapitulace DPH" }
  - { rate_pct_as_printed: null, base_net: 600.00, vat: 0.00, source_ref: "s. 1, rekapitulace, řádek bez sazby" }
lines:
  - line_no: 1
    source_ref: "faktura-horak-1187.pdf, s. 1, ř. 1"
    description_verbatim: "2104 HOVĚZÍ ZADNÍ VAK. CHL."
    supplier_item_code: "2104"
    barcode: null
    quantity: 12.4
    unit_verbatim: "kg"
    unit_price: 289.00
    unit_price_basis: net
    line_total: 3583.60
    line_total_basis: net
    vat_rate_pct_as_printed: 12
    item_id: "itm-hovezi-zadni"
    item_name: "Hovězí zadní"
    match_method: supplier_code
    match_state: confirmed
    match_reason: "kód 2104 uložen u položky"
    conversion_factor: 1
    conversion_source: units_convert
    base_quantity: 12.4
    base_unit: kg
    price_per_base_unit_net: 289.00
    last_paid: { price_per_base_unit_net: 259.00, date: 2026-12-04, record_key_or_invoice_id: "bistro-u-lipy/řeznictvíhorák/FV-2026-1102/invoice", same_supplier: true }
    price_change: { pct: 11.6, czk_per_base_unit: 30.00, czk_on_this_invoice: 372.00 }
    flags: [price_up]
    unreadable: []
  - line_no: 3
    source_ref: "faktura-horak-1187.pdf, s. 1, ř. 3"
    description_verbatim: "3301 ŠPEKÁČKY 10x100G"
    supplier_item_code: "3301"
    barcode: null
    quantity: 3
    unit_verbatim: "bal"
    unit_price: 189.00
    unit_price_basis: net
    line_total: 567.00
    line_total_basis: net
    vat_rate_pct_as_printed: 12
    item_id: null
    item_name: null
    match_method: none
    match_state: new_item_proposed
    match_reason: "žádná položka ani uložené párování; navržena nová položka Špekáčky (kg)"
    conversion_factor: null
    conversion_source: none
    base_quantity: null
    base_unit: null
    price_per_base_unit_net: null
    last_paid: null
    price_change: null
    flags: [new_item]
    unreadable: []
  - line_no: 4
    source_ref: "faktura-horak-1187.pdf, s. 1, ř. 4"
    description_verbatim: "1502 SLANINA KRT"
    supplier_item_code: "1502"
    barcode: null
    quantity: 2
    unit_verbatim: "KRT"
    unit_price: 640.00
    unit_price_basis: net
    line_total: 1280.00
    line_total_basis: net
    vat_rate_pct_as_printed: 12
    item_id: "itm-slanina"
    item_name: "Slanina anglická"
    match_method: approved_mapping
    match_state: confirmed
    match_reason: "uložené párování Řeznictví Horák, „1502 SLANINA KRT“"
    conversion_factor: null
    conversion_source: none
    base_quantity: null
    base_unit: null
    price_per_base_unit_net: null
    last_paid: null
    price_change: null
    flags: [unit_mismatch]
    unreadable: []
  # line 2 (vepřová plec, 8,0 kg × 129,00, beze změny ceny) omitted here for length
non_goods_lines:
  - { kind: deposit, description_verbatim: "Přepravka E2 - záloha", quantity: 4, unit_verbatim: "ks", amount: 600.00, basis: net, vat_rate_pct_as_printed: null, source_ref: "s. 1, ř. 5" }
  - { kind: rounding, description_verbatim: "Zaokrouhlení", quantity: null, unit_verbatim: null, amount: -0.11, basis: gross, vat_rate_pct_as_printed: null, source_ref: "s. 1, součty" }
deposits:
  - { packaging: "přepravka E2", issued: 4, returned: 0, net_amount: 600.00, balance_known: false }
checks:
  - { check: duplicate, result: ok, detail: "žádná jiná FV-2026-1187 od IČO 12345678; žádná jiná faktura 7 838,00 Kč z 18. 12.", evidence: "invoice records + list_invoices, 21. 6.-20. 12. 2026" }
  - { check: price_change, result: flag, detail: "Hovězí zadní +11,6 %, +30,00 Kč/kg, na faktuře +372,00 Kč", evidence: "ř. 1 vs FV-2026-1102 ze 4. 12." }
  - { check: quantity_vs_order, result: cannot_check, detail: "objednávka ani dodací list nebyly k dispozici", evidence: null }
  - { check: vat_arithmetic, result: ok, detail: "řádky = základ 6 462,60; 12 % = 775,51; zaokrouhlení -0,11 samostatně", evidence: "figures block" }
  - { check: credit_note_link, result: not_applicable, detail: "není dobropis", evidence: null }
  - { check: deposits_separated, result: ok, detail: "600,00 Kč zálohy mimo zboží", evidence: "ř. 5" }
  - { check: quality_remarks, result: flag, detail: "chlazené maso, teplota při příjmu nezaznamenána", evidence: "faktura ani e-mail ji neuvádí" }
  - { check: future_date, result: ok, detail: "vystavení i DUZP 18. 12. 2026", evidence: null }
  - { check: supplier_known, result: ok, detail: "v seznamu dodavatelů", evidence: "list_suppliers" }
  - { check: double_receipt, result: ok, detail: "žádná inventura po 18. 12.", evidence: "list_stock_counts 18.-20. 12." }
quality_remarks:
  - { kind: temperature_not_recorded, text_verbatim: null, source_ref: "faktura-horak-1187.pdf" }
summary_cs: "Řeznictví Horák FV-2026-1187 z 18. 12., 7 838,00 Kč s DPH: 1 položka zdražila, 1 jednotka nesedí, 1 nová položka. Zálohy 600,00 Kč mimo zboží."
hand_over:
  - { step: 1, line_no: null, action: "nahrát doklad do Hospodskej (sken faktury)", where: "aplikace Hospodskej, faktury" }
  - { step: 2, line_no: 4, action: "„Je to balení?“: zadat kg v jednom kartonu podle dodavatele", where: "karta faktury, řádek 4" }
  - { step: 3, line_no: 3, action: "„Založit novou položku“ Špekáčky (kg), až potvrdíte 1 bal = 10 × 100 g", where: "karta faktury, řádek 3" }
  - { step: 4, line_no: 1, action: "zkontrolovat zdražení hovězího, pak „Naskladnit“", where: "karta faktury" }
hospodskej: null
stock_written: false
approval_state: draft
approved_by: not given
approved_at: null
```
