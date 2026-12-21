# Join keys, the normalisation ladder, windows and integrity checks

Load this before joining anything.

The same draught beer is four strings in four places: `Pilsner 0,5` (POS, PLU
107), `Plzeň 12° 0,5 l` (recipe), `PU 12° sud 50l` (brewery invoice), `Pilsner
Urquell sud 50 l` (stock). The first two are one product; the last two are one
stock item. **Product and stock item join only through the recipe**, never by
name likeness.

## The anchors

| Anchor | Links | Source of truth | Key form |
|---|---|---|---|
| Product / PLU | sales lines ↔ recipes | POS catalogue | `plu:<digits>`, else `name:<normalised>` + `size_normalized` |
| Stock item | recipe lines ↔ movements ↔ write-offs ↔ invoice lines ↔ counts | Stock catalogue (`list_stock_items` or the stock export) | catalogue id |
| Supplier | invoices ↔ stock items ↔ suppliers | **IČO** on the invoice or ISDOC | `ico:<8 digits>` |
| Invoice | invoice ↔ lines ↔ receipts | supplier + invoice number | `<supplier_key>#<number>` |
| Business day | every activity row | the setup's boundary, or the closing window | date |
| Closing | closing ↔ cash operations ↔ payments in its window | the closing record | closing id |
| Bill | sales lines ↔ payments ↔ storno | the POS | `<source>:<till>:<number>` |

**Normalise toward the source of truth**, not the side with more rows: the POS
catalogue decides product spelling even when the recipe sheet is tidier.

**The supplier key is IČO, not the name.** `Makro Cash & Carry ČR s.r.o.` and
`MAKRO ČR` are one supplier when the IČO agrees. `list_suppliers` returns no
IČO, so it comes from invoices; without one anywhere, a supplier joins by name
only as a proposal. **An IČO has eight digits, leading zeros included.** A
variable symbol is never an invoice key; two suppliers can both issue
`2026-0815`.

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

- **Rungs 1 to 4 may be proposed as one class**, with examples. **Rungs 5 and 6
  carry their own proposal**: they change meaning when wrong.
- **Rung 5 normalises the size's format, never its value.** `Pilsner 0,3` and
  `Pilsner 0,5` stay two products; name and size are compared separately.
- **Two candidates match nothing.** `Rum 4cl` against `Rum Diplomático 4 cl` and
  `Rum Božkov 4 cl` is reported with both for the manager to choose.
- **Compare normalised, store and show verbatim.** The manager searches by what
  the POS prints. **Every rule that fires is logged** in `_normalizations`.
  **Rules on `### Schválená párování` apply automatically, and only those.**

## Date windows by entity

| Kind | Tabs | What the window does |
|---|---|---|
| Activity | `sales_lines`, `payments`, `closings`, `cash_operations`, `stock_movements`, `write_offs`, `attendance`, `shifts` | Scoped by `business_day`; outside it is class `window` |
| Reference | `stock_items`, `recipes`, `recipe_lines`, `suppliers` | Current state with `as_of`; never windowed |
| History | `invoices`, `invoice_lines`, the last stock count before the window | Kept for a lookback (the setup's value, else **60 days, stated as a default**), labelled history, never in the window's totals |

## Assigning the business day

A 01:12 sale with a 04:00 boundary belongs to the previous date. A closing's
window outranks the boundary for the rows it covers (`closing_window`).
**Without a boundary**, rows between midnight and the latest closing time in the
opening hours are flagged `business_day_ambiguous` and assigned to no day; with
no opening hours either, the band is 00:00 to 06:00, stated as an assumption.

## File signatures

| Entity | Recognised by (Czech or English headers) |
|---|---|
| Sales lines | bill or účet number + time + product or PLU + quantity + price |
| Payments | bill number + payment method + amount |
| Terminal settlement | date and time + amount + terminal or batch id |
| Closing | date or window + cash counted or expected + card total |
| Stock movements | item + quantity change + type or doklad (příjemka, výdejka) |
| Invoice | ISDOC XML, or supplier + invoice number + lines with quantity and price |
| Stock count | item + counted quantity + unit, one date |
| Attendance | person or id + arrival + departure |

A file missing a signature column is unrecognised and named, never loaded with
the gap filled.

## Integrity checks

In code, on every row, after the join. Each failure is a named flag, counted,
shown with examples, fixed nowhere silently.

| Flag | Test | What happens |
|---|---|---|
| `vat_basis_mixed` | Net and gross in one total, or a column whose basis nothing states | No total across bases |
| `negative_not_return` | Negative quantity or amount with no storno, return or dobropis marker | Kept, out of totals until explained |
| `outside_opening_hours` | Bill time outside that day's opening hours | Counted; late ringing-up and a POS clock an hour off are both readings |
| `sale_before_product` | Sale before the product's creation or the recipe's `effective_from` | A clock or import problem, reported first |
| `future_timestamp` | Any time after the run | That source sets no window |
| `bill_total_mismatch` | Lines, bill total and payments of one bill disagree | All three figures shown per bill |
| `units_conflict` | One key, two units, no stated conversion | Each quantity in its own unit, no total |
| `possibly_truncated` | A connector list returned exactly its limit, even per day | Tab may be incomplete, said |
| `business_day_ambiguous` | No boundary; row in the ambiguous band | Assigned to no day |
