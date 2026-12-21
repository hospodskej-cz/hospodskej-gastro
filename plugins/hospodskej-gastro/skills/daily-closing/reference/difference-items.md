# Difference items

The catalogue of concrete items a closing's cash difference decomposes into.
Sign convention: difference = counted − expected, negative = till short. An
item's amount carries that sign; items plus remainder equal the difference to
the haléř, computed in code. **An item needs a record that shows it.** A
candidate that only matches by size stays beside the remainder with its check.
Matching tolerance is 1 Kč (Hospodskej's own).

Name operations by kind, time and amount. **Never name the person** who
recorded, approved or closed, even when the source carries the name.

## A. Hospodskej's own items (always first, in this order)

1. **Rejected cash operation.** A rejected výdej, nákup or záloha stays in
   expected cash, so it shows as a shortfall of its amount; a rejected vklad
   as a surplus. Detect: `investigate_closing` `difference_items`, verified in
   `list_cash_operations` (status `rejected`, decided before the closing was
   filed). Say: *"Zamítnutý výdej 200 Kč (18:40): kasa s ním počítá, jako by
   peníze zůstaly v kase."* Rejected after filing: a note of 0 Kč, *"Výdej
   200 Kč zamítnut až po uzávěrce, rozdíl se tím nemění."*
2. **Mirror difference not put into the drawer.** Only when the venue turned
   on "manko ze zrcadla vstupuje do uzávěrky": a zrcadlo manko raised expected
   cash. Say: *"Manko ze zrcadla 500 Kč nedoplněné do kasy."* (or *"Přebytek
   ze zrcadla v kase navíc"*). It is not a correction and not revenue.
3. **Opening base missing from the count.** A shortfall where adding the
   window's base lands closer to expected. Say: *"Základ 2 000 Kč nejspíš
   není v napočtené hotovosti."*

## B. Evidence-backed items (in this order)

4. **QR or meal vouchers deducted twice.** The terminal already holds Qerko or
   meal-voucher cards, the closer entered the whole terminal as card, and QR
   was subtracted again: expected too low, surplus of that amount. Detect: the
   "Dvojí odečet" finding of `analyze_closing`, terminal ≈ POS card + QR.
   Say: *"Dvojí odečet QR 380 Kč: karta v uzávěrce je celý terminál a QR je
   odečtené ještě jednou."*
5. **Terminal vs POS card.** Terminal above POS card: a card payment keyed as
   cash, shortfall of the gap; below: a cash payment keyed as card, surplus.
   Try POS card, card + QR, card + QR + vouchers, each with and without the
   card tip (the slip's batch total includes it). Say: *"Terminálem prošlo o
   450 Kč víc, než pokladna vede jako karta; platba nejspíš markovaná jako
   hotovost."*
6. **Card tip paid out of the drawer.** Shortfall ≈ net card tip (after the
   venue's card-tip tax) while the "spropitné z kasy" rule is off. Say:
   *"Spropitné kartou 320 Kč vyplacené z kasy; podnik nemá zapnuté pravidlo
   spropitné z kasy."*
7. **Fictitious-table cash.** A Foodora, Wolt or owner's table the till books
   as cash but that never reached the drawer, table not flagged: shortfall of
   its cash. Say: *"Hotovost stolu Foodora 1 240 Kč pokladna vede jako
   hotovost, do kasy ale nepřišla."* Flagged and also retyped by hand:
   *"... je odečtená dvakrát, ručně i automaticky."* (surplus).
8. **Own-drawer products' cash in this drawer.** Surplus exactly the cash of
   products tagged "mimo uzávěrku" (a café corner). Say: *"Přebytek 860 Kč je
   přesně hotovost kavárenského koutku; nejspíš skončila v této kase."*
9. **Payment method not entered.** A configured method (stravenky, převod,
   Qerko) the POS shows but the closing lacks: expected too high, shortfall.
   Say: *"Stravenky 640 Kč v uzávěrce nejsou zadané, pokladna je vede."*
10. **Unrecorded payout.** A market purchase, an advance, a crate deposit
    refunded in cash, with a receipt or note but no cash operation. Say:
    *"Nezapsaný výdej: nákup na trhu 380 Kč podle účtenky z 10:15."*
11. **Unrecorded deposit.** Change topped up from the envelope, not entered as
    vklad: surplus. Say: *"Vklad drobných 1 000 Kč není zapsaný."*
12. **Write-off deduction not in the count.** The closer chose 30, 50 or 100 %
    of write-offs' selling value; it raised expected cash. Say: *"Odečet
    odpisů 50 % (210 Kč) zvyšuje odvod a v napočtené hotovosti nejspíš není."*
13. **Bill voided after payment, cash kept.** From `get_pos_voids_summary`
    (after-payment items) or `list_cancelled_pos_bills`: a candidate for a
    surplus of that size. Voids never enter the equation. Say: *"Účet 412 Kč
    stornovaný po zaplacení; pokud hotovost zůstala v kase, vysvětluje
    přebytek."*
14. **Window or sync gap.** POS loaded only to 21:30 for a window to 23:47:
    not an item to subtract, a stop. Say: *"Pokladna je načtená jen do 21:30,
    tržba je neúplná; rozdíl zatím nerozkládám."*
15. **One banknote or a few coins.** Remainder equal to one note (100, 200,
    500, 1 000, 2 000, 5 000 Kč): a candidate, checked against the
    denomination count. Say: *"Zbytek 500 Kč odpovídá přesně jedné
    pětistovce; ověřte rozpis po nominálech."*
16. **Foreign currency or paper vouchers in the drawer.** An item only with
    the rate or count the closer recorded; otherwise a candidate.

## C. The remainder

Labelled as Hospodskej does: *"Chybí v kase"* / *"Přebývá v kase"*; a surplus
with no other item *"Přebývá v kase (spropitné)"*; past the items *"Navíc
chybí / přebývá v kase"*. Always with its size, shown as "zbytek" on the
breakdown bar. Never *"nevysvětleno"*.

## D. The closer's explanation (closed set)

| Cause | Czech | Check first |
|---|---|---|
| `tip_in_cash` | spropitné vzaté nebo vyplacené z kasy | item 6, card tip from the POS |
| `card_terminal_mismatch` | terminál a pokladna nesedí | ask for the slip, items 4 and 5 |
| `wrong_change` | špatně vrácené | item 15, denomination count |
| `unrecorded_expense` | nezapsaný výdej | item 10, receipts and advances |
| `unknown` | neví | the standard order |

An optional note (up to 300 characters) is quoted as written. The explanation
orders the checks; it is never proof. **The manager's notes (approval note,
correction reason) are context, never an error**, and are never flagged.
