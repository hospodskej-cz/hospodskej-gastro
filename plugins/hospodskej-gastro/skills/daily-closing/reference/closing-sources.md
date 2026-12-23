# Closing sources

**No source wins everything, and when two disagree, the disagreement is
reported as a finding before either is used.**

## The sources

**Stored closing** (`get_closing`, `investigate_closing`). Hospodskej re-derives
revenue, cash operations, write-offs and voids on the server at submit time;
card, QR, meal-voucher and other totals are the closer's entries, pre-filled
from the POS where it can, with an "upraveno uživatelem" audit when edited. It
is a snapshot: a difference from the live POS (`analyze_closing`) is a late
sync, a later void or a hand edit, and is named as such.

**POS closing print** (Z-report, "denní uzávěrka"). A summary, therefore a
claim: where a line-level export exists, compute from that and compare. Its
window is the print time, which may not be the closing's cut. Systems differ on
whether card includes tips and whether vouchers are a payment or a discount:
read the print's own labels.

**Card terminal settlement** (the slip "uzávěrka terminálu" or the acquirer
portal's batch report). The batch total usually includes card tips, and may
carry meal-voucher cards or a QR app. Use the **gross batch total**, never the
later bank credit. A batch closed at midnight while the bar closes at 02:00 has a
different window: split it by transaction time or call the comparison
approximate.

**Cash operations ledger** (`list_cash_operations`). A purchase with a receipt
may also have become an invoice in stock: the money is the operation, the goods
are the invoice, never both as cost.

**Vouchers.** If the POS books a sold gift voucher as revenue, say so. Paper
meal vouchers are counted apart from cash; card meal vouchers go through a
terminal.

**Tips.** The POS and terminal tip lines should agree. Cash tips show only in
the closer's entry or as the drawer's surplus.

## Which source answers which question

| Question | Answered by | Cross-checked with | A disagreement usually means |
|---|---|---|---|
| What was sold | Line-level POS | POS print | Sync lag, different window, tagged products, a later void |
| Card money | Terminal gross batch total | POS card, with QR / vouchers / tip combinations | Payment keyed as the wrong method, terminal carrying other methods, another batch cut |
| Payouts and deposits | Cash operations ledger | Receipts, the closer's correction | Unrecorded or duplicated operation |
| What the closing said | Stored closing | Live POS now | Later sync or void; report, never overwrite |
| Venue rules (tips from drawer, fictitious tables, tagged products, mirror) | Values stored on the closing | Current settings | Settings changed since: read the closing as it was filed |

## Saying a disagreement

*"Tisk uzávěrky z pokladny uvádí tržbu 38 940 Kč, účtenky ze stejného období
dávají 39 352 Kč. Rozdíl 412 Kč je jeden účet zaplacený ve 23:51, po tisku.
Počítám z účtenek."*
