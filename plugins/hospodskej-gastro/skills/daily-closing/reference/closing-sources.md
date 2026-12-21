# Closing sources

A closing is checked against several records of the same evening, and each
one answers a different question. **No source wins everything, and when two
disagree, the disagreement is reported as a finding before either is used.**

## The sources

**Stored closing** (`get_closing`, `investigate_closing`). What was filed:
Hospodskej re-derives revenue, cash operations, write-offs and voids on the
server at submit time and never trusts the kiosk's screen. The card, QR,
meal-voucher and other totals are the closer's entries, pre-filled from the
POS where it can (bank transfer, card), with an "upraveno uživatelem" audit
when edited. It is a snapshot: a sale synced or a bill voided later is not
in it, and that is correct.

**Live POS for the same window** (`analyze_closing` compares it with the
stored closing; `get_open_period_payments` for the period not yet closed).
Line-level and current. A difference from the stored closing is a late sync,
a later void, or a hand edit, and is named as such.

**POS closing print** (Z-report, "denní uzávěrka" from Dotykačka, Storyous,
HUGO and others). A summary, therefore a claim
(`../../../shared/absent-is-not-zero.md`). Its window is the print time, which
may not be the closing's cut. Systems differ on whether card includes tips and
whether vouchers are a payment or a discount: read the print's own labels.

**POS export** (bills and items, CSV or XLSX). Line-level: compute from it and
compare with the print. Identify it by its header row, never its file name.

**Card terminal settlement** (the slip "uzávěrka terminálu" or the acquirer
portal's batch report: GP webpay, ČSOB, KB SmartPay, Global Payments,
Worldline). What the cards really paid. The batch total usually includes card
tips, and the terminal may also carry meal-voucher cards or a QR app,
depending on the venue's acquirer setup. Use the **gross batch total**, never
the later bank credit (fees deducted). A terminal that closes its batch at
midnight while the bar closes at 02:00 has a different window: split it by
transaction time or say the comparison is approximate.

**Cash operations ledger** (`list_cash_operations`). Payouts and deposits
recorded as they happened. Pending and approved count, rejected does not, and
a pending one never blocks a closing. A purchase with a receipt may also have
become an invoice in stock: the money is the operation, the goods are the
invoice, never both as cost.

**Drawer count.** The only source for cash physically present. A
denomination breakdown (how many 5 000 / 2 000 / ... / 1 Kč) is what turns a
"one banknote" candidate into a finding or kills it.

**Vouchers.** A gift voucher sold is a liability, not revenue; if the POS
books it as revenue, say so. A voucher redeemed is a payment method. Paper
meal vouchers sit in the drawer and are counted apart from cash; card meal
vouchers go through a terminal.

**Tips.** Card tips: the POS tip line and the terminal's tip line, which
should agree. Cash tips: recorded nowhere except the closer's entry or as the
drawer's surplus.

**Delivery platforms.** Foodora, Wolt and similar settle by bank transfer.
Their bills on the till are cash the drawer never sees (a fictitious table in
Hospodskej).

## Which source answers which question

| Question | Answered by | Cross-checked with | A disagreement usually means |
|---|---|---|---|
| What was sold | Line-level POS (connector or export) | POS print | Sync lag, different window, tagged products, a later void |
| Card money | Terminal gross batch total | POS card, with QR / vouchers / tip combinations | Payment keyed as the wrong method, terminal carrying other methods, batch cut at another time |
| Cash present | Drawer count | Expected cash | The difference itself: decompose it |
| Payouts and deposits | Cash operations ledger | Receipts, the closer's correction | Unrecorded or duplicated operation |
| What the closing said | Stored closing | Live POS now | Later sync or void; report, never overwrite |
| Venue rules (tips from drawer, fictitious tables, tagged products, mirror) | The values stored on the closing | Current settings | Settings changed since: read the closing as it was filed |

## Saying a disagreement

*"Tisk uzávěrky z pokladny uvádí tržbu 38 940 Kč, účtenky ze stejného období
dávají 39 352 Kč. Rozdíl 412 Kč je jeden účet zaplacený ve 23:51, po tisku.
Počítám z účtenek."*

*"Terminál 21 380 Kč, pokladna karta 20 930 Kč. Rozdíl 450 Kč sedí na jednu
platbu kartou, kterou pokladna vede jako hotovost."*

## The files-route minimum

Without the connector, three records make a closing checkable: the POS print
or export, the terminal settlement and the drawer count. Each missing one is
named with what it leaves unchecked: no terminal, card unverified; no count,
no difference; no export, revenue rests on the print's claim.
