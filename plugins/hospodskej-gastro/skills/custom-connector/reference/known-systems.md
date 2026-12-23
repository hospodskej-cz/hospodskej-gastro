# Known systems and the scheduled-export spec

**Re-verify at build time**; nothing here replaces the rung 1 and 2 checks in
`access-ladder.md`.

## First question for a Hospodskej venue

Hospodskej's own integrations bring these systems' data into the Hospodskej app.
The manager connects them there; the plugin connects nothing.

| System | What Hospodskej reads | What it does not |
|---|---|---|
| Dotykačka (POS) | Sales near-live (webhook plus sync), products, stock both ways, product mapping | Printers, payment-method and till settings |
| Storyous (POS) | Paid bills with lines (polled), menu, daily menu, tables | Open bills, stock, webhooks; some field meanings unverified |
| HUGO POS | Paid bills with lines (polled), products | Stock, recipes, daily menu, webhooks |
| ABX HARSYS6 (POS) | Receipts, products, recipes (the till's BOM), closings, a stock mirror; pushed by a read-only agent in the venue | Anything outside the one selected till; writes to HARSYS stock |
| NFCtron (cashless, events) | Sales revenue of one event and its stands | Product lines |
| DISH | Reservations only | POS sales |
| Bookio (reservations) | Login verified and stored | Reservations are **not loaded yet** |

**The connector serves less than the app holds** (its tools:
`../../../shared/connectors.md`). **It has no bill-line tool**, so line-level
sales need a POS export even when the POS is integrated. Say that, never "it's all
connected".

## The usual route without Hospodskej

Systems and their exports are listed in `../../../shared/connectors.md`; an export
is rung 7. Exceptions: rung 3 where the POS tariff or a cloud accounting tool
includes an API; rung 4 for local POS software; a paper reservation book is
photographed, not connected. A card terminal's daily statement is downloaded by
the manager or e-mailed from the bank portal; ask the bank about an API.

## Scheduled-export spec template

Filled in per source and handed over as-is. For a POS bill export, every field
required:

| Field | Type, format | Notes |
|---|---|---|
| `till_id` | text | The till or terminal as the POS names it |
| `bill_number`, `plu` | text | Unchanged, leading zeros kept |
| `line_no` | integer | Order within the bill |
| `sold_at` | timestamp, ISO 8601 **with offset** | `2026-12-19T01:12:00+01:00` |
| `product_name` | text | Verbatim, size included |
| `qty`, `unit` | decimal, text | Negative only for storno or return |
| `unit_price`, `line_total` | decimal, Kč | |
| `price_basis` | `s DPH` / `bez DPH` | One basis per file, never mixed |
| `vat_rate` | decimal, % | From the POS product setup |
| `line_kind` | `prodej` / `storno` / `vratka` / `sleva` / `personál` | |
| `payment_method` | text, as the POS names it | On the payment file; one row per payment, a split bill is several |
| `tip` | decimal, Kč | On the payment file; blank when none, never 0 for unknown |

- **Format:** CSV, UTF-8, header row, separator stated, quoted text, decimal
  point.
- **Naming:** `<system>_<entity>_<YYYY-MM-DD>.csv`, dated by business day.
- **Landing folder:** the one named in setup `### Exporty`.
- **Cadence:** daily, landing after the business day closes and the closing is
  filed (a 02:00 bar: by 04:30, not at midnight).
- **Window:** one business day per file, cut at the venue's boundary, plus a
  rolling re-export of the last 7 days.
- **Late or corrected records:** a storno made after export appears in the next
  re-export; the newest file wins per `bill_number` + `line_no`.
- **Owner, as a role**, even when no name is known.
- **How silent failure is detected:** `data-consolidate` reports a file older than
  its cadence, and a renamed or dropped column instead of loading the file.

Terminal statement: `terminal_id`, `batch_id`, `paid_at` with offset, `amount`,
`tip`, `card_type`, `settlement_date`. Invoices: ISDOC where the supplier offers
it, else PDF; key fields: supplier IČO, invoice number, issue date and DUZP, lines
with quantity, pack unit, unit price, VAT rate and basis.
