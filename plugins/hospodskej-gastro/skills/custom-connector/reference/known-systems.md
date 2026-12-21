# Known systems and the scheduled-export spec

A head start, not an answer. **Re-verify at build time**: a system's access
changes with its tariff, version and dealer. This table never replaces the
rung 1 and 2 checks in `access-ladder.md`.

## First question for a Hospodskej venue

**Does it already come through the Hospodskej connector?** Hospodskej's own
integrations (backend `service/integrations/`) bring these systems' data into
the Hospodskej app, and from there the read-only connector serves what its
tools expose. The manager connects them in the Hospodskej app; the plugin
connects nothing.

| System | What Hospodskej reads | What it does not | Connect method in the app |
|---|---|---|---|
| Dotykačka (POS) | Sales near-live (webhook plus sync), products, stock both ways, product mapping | Printers, payment-method and general till settings (not exposed by its API) | Admin login / OAuth |
| Storyous (POS) | Paid bills with lines (polled), menu, daily menu, tables | Open bills, stock, webhooks. Some field meanings not yet verified against a live merchant | Merchant credentials |
| HUGO POS | Paid bills with lines (polled), products | Stock, recipes, daily menu, webhooks | Account login |
| ABX HARSYS6 (POS) | Receipts, products, recipes (the till's BOM), closings, a stock mirror; pushed by a read-only agent on the venue's network | Anything outside the one selected till; writes to HARSYS stock | Agent paired with the venue code |
| NFCtron (cashless, events) | Sales revenue of one event and its stands | Product lines | Hub login, then event selection |
| DISH | Reservations only | POS sales | SSO login |
| Bookio (reservations) | Login verified and stored | Reservations are **not loaded yet** | Login |

**What the connector itself serves** is narrower than what the app holds: day
revenue totals (`get_revenue`), voids, closings, cash operations, stock items,
movements and counts, invoices, recipes, suppliers, shifts and attendance. **It
has no bill-line tool**, so line-level sales for `data-consolidate` still need
a POS export even when the POS is integrated. Say that, rather than "it's all
connected".

## The landscape and the usual route

| Kind | Systems seen in Czech venues | Usual route without Hospodskej |
|---|---|---|
| POS | Dotykačka, Storyous, HUGO POS, HARSYS, others | Rung 7: the daily bill-and-item export; rung 3 where the tariff includes an API; rung 4 for local POS software |
| Cashless / festival | NFCtron | The event export |
| Reservations | Bookio, DISH, paper book | The reservation export; a paper book is photographed, not connected |
| Accounting | Pohoda, Money S3, ABRA Flexi, iDoklad, Fakturoid | Rung 7: the accountant's periodic XML or CSV export. A cloud tool may document an API (rung 3: check the vendor's docs and the venue's plan); local accounting often sits on the accountant's own PC, so rung 7 |
| Card terminal | Bank or acquirer portals (ČSOB, KB SmartPay, Global Payments, Worldline, GP webpay) | Rung 7: the daily settlement statement downloaded or e-mailed from the merchant portal. Whether an API exists for a small merchant varies: ask the bank |
| Suppliers | Makro, wholesalers, breweries, farms | Invoices as PDF, ISDOC or photo into a mailbox folder or the invoice scanner; nothing to connect |

**For MCPs, say "check whether the vendor publishes one".** None is recorded
here as verified.

## Scheduled-export spec template

Filled in per source and handed over as-is. Example for a POS bill export:

| Field | Type | Unit / format | Required | Notes |
|---|---|---|---|---|
| `till_id` | text | | yes | The till or terminal as the POS names it |
| `bill_number` | text | | yes | Unchanged, leading zeros kept |
| `line_no` | integer | | yes | Order within the bill |
| `sold_at` | timestamp | ISO 8601 **with offset** (`2026-12-19T01:12:00+01:00`) | yes | Naive times break business-day assignment |
| `plu` | text | | yes | The POS product id, unchanged |
| `product_name` | text | as printed | yes | Verbatim, size included |
| `qty` | decimal | pieces or the POS unit, decimal point | yes | Negative only for storno or return |
| `unit` | text | | yes | |
| `unit_price`, `line_total` | decimal | Kč, decimal point | yes | |
| `price_basis` | text | `s DPH` / `bez DPH` | yes | One basis per file, stated, never mixed |
| `vat_rate` | decimal | % as set on the product | yes | From the POS product setup |
| `line_kind` | text | `prodej` / `storno` / `vratka` / `sleva` / `personál` | yes | |
| `payment_method` | text | as the POS names it | on the payment file | One row per payment; a split bill is several |
| `tip` | decimal | Kč | on the payment file | Blank when none, never 0 for unknown |

- **Format:** CSV, UTF-8, header row, semicolon or comma stated, quoted text.
- **Naming:** `<system>_<entity>_<YYYY-MM-DD>.csv`, dated by business day
  (`dotykacka_uctenky_2026-12-19.csv`).
- **Landing folder:** the venue's export folder named in setup `### Exporty`.
- **Cadence:** daily, landing after the business day closes and the closing is
  filed (a 02:00 bar: by 04:30, not at midnight).
- **Window:** one business day per file, cut at the venue's boundary, plus a
  rolling re-export of the last 7 days.
- **Late or corrected records:** a storno made after export appears in the next
  re-export; the newest file wins per `bill_number` + `line_no`.
- **Owner, as a role:** "the POS dealer who configures exports", "the
  accountant", "the manager who downloads the terminal statement", even when no
  name is known.
- **How silent failure is detected:** `data-consolidate`'s freshness check
  reports a file older than its cadence on the first line; its header-signature
  check reports a renamed or dropped column instead of loading the file.

Terminal statement: `terminal_id`, `batch_id`, `paid_at` with offset, `amount`,
`tip`, `card_type`, `settlement_date`. Invoices: ISDOC where the supplier
offers it, else PDF; the key fields are supplier IČO, invoice number, issue date
and DUZP, lines with quantity, pack unit, unit price, VAT rate and basis.
