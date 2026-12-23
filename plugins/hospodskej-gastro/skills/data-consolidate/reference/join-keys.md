# Join keys, the normalisation ladder, windows and integrity checks

## The anchors

| Anchor | Links | Source of truth |
|---|---|---|
| Product / PLU | sales lines (`Pilsner 0,5`), recipes (`Plzeň 12° 0,5 l`) | POS catalogue |
| Stock item | recipe lines, movements, write-offs, invoice lines, counts | Stock catalogue (`list_stock_items` or the stock export) |
| Supplier | invoices, stock items, suppliers | **IČO** on the invoice or ISDOC |
| Invoice | invoice, lines, receipts | supplier + invoice number |
| Business day | every activity row | the setup's boundary, or the closing window |
| Closing | closing, cash operations, payments in its window | the closing record |
| Bill | sales lines, payments, storno | the POS |

Key forms are in the venue-dataset contract. **Normalise toward the source of
truth**, not the side with more rows.

**The supplier key is IČO, not the name**: eight digits, leading zeros included,
read from invoices; without one, a supplier joins by name only as a proposal. A
variable symbol is never an invoice key.

## The normalisation ladder

In order; stop at the first rung that gives a unique match.

| Rung | Transformation | Example |
|---|---|---|
| 1 | Trim, collapse inner spaces | `Kofola  0,3 ` → `Kofola 0,3` |
| 2 | Case-fold | `KOFOLA` → `kofola` |
| 3 | Strip diacritics | `Plzeň` → `plzen` |
| 4 | Punctuation, degree signs | `12°`, `12st.` → `12` |
| 5 | Size suffix to one format, kept in `size_normalized` | `0,5 l`, `0.5l`, `500 ml` → `0.5 l`; `4cl` → `0.04 l` |
| 6 | Leading zeros in PLU and IČO | `107` ↔ `0107` only if the padded form exists on the other side |

- **Rungs 1 to 4 may be proposed as one class. Rungs 5 and 6 carry their own
  proposal**: they change meaning when wrong.
- **Rung 5 normalises the size's format, never its value.** `Pilsner 0,3` and
  `Pilsner 0,5` stay two products.
- **Two candidates match nothing.** `Rum 4cl` against two rums at 4 cl is reported
  with both, for the manager to choose.

## Date windows by entity

| Kind | Tabs | What the window does |
|---|---|---|
| Activity | The contract's activity tabs and `shifts` | Scoped by `business_day`; outside it is class `window` |
| Reference | `stock_items`, `recipes`, `recipe_lines`, `suppliers` | Current state with `as_of`; never windowed |
| History | `invoices`, `invoice_lines`, the last stock count before the window (the opening balance for `stock-variance`) | Kept for a lookback (the setup's value, else **60 days, stated as a default**), labelled history, never in the window's totals |

## Assigning the business day

By the setup's boundary; a closing's window outranks it for the rows it covers.
**Without a boundary**, rows between midnight and the latest closing time in the
opening hours are flagged `business_day_ambiguous` and assigned to no day; with no
opening hours either, the band is 00:00 to 06:00, stated as an assumption.

## File signatures

Czech or English headers:

- **Sales lines**: bill (účet) number, time, product or PLU, quantity, price
- **Payments**: bill number, payment method, amount
- **Terminal settlement**: date and time, amount, terminal or batch id
- **Closing**: date or window, cash counted or expected, card total
- **Stock movements**: item, quantity change, type or doklad (příjemka, výdejka)
- **Invoice**: ISDOC XML, or supplier, invoice number, lines with quantity and
  price
- **Stock count**: item, counted quantity, unit, one date
- **Attendance**: person or id, arrival, departure

A file missing a signature column is unrecognised, never loaded with the gap
filled.

## Integrity checks

In code, on every row, after the join. Each flag is counted, shown with examples,
fixed nowhere silently.

| Flag | Test | What happens |
|---|---|---|
| `vat_basis_mixed` | Net and gross in one total, or a column whose basis nothing states | No total across bases |
| `negative_not_return` | Negative with no storno, return or dobropis marker | Kept, out of totals until explained |
| `outside_opening_hours` | Bill time outside that day's hours | Counted; late ringing-up or a wrong POS clock |
| `sale_before_product` | Sale before the product's creation or the recipe's `effective_from` | Clock or import problem, reported first |
| `future_timestamp` | Any time after the run | That source sets no window |
| `bill_total_mismatch` | Lines, bill total and payments of one bill disagree | All three figures shown per bill |
| `units_conflict` | One key, two units, no stated conversion | Each quantity in its own unit, no total |
| `possibly_truncated` | A connector list returned exactly its limit, even per day | Tab may be incomplete, said |
| `business_day_ambiguous` | Row in the ambiguous band, no boundary | Assigned to no day |
