# Difference items

Difference = counted − expected, negative = till short; an item's amount
carries that sign. Matching tolerance is 1 Kč (Hospodskej's own). Each quoted
sentence is what to say.

Name operations by kind, time and amount. **Never name the person** who
recorded, approved or closed, even when the source carries the name.

## A. Hospodskej's own items (always first, in this order)

1. **Rejected cash operation.** A rejected výdej, nákup or záloha stays in
   expected cash: a shortfall of its amount; a rejected vklad: a surplus.
   Verify in `list_cash_operations` (status `rejected`, decided before the
   closing was filed). *"Zamítnutý výdej 200 Kč (18:40): kasa s ním počítá, jako
   by peníze zůstaly v kase."* Rejected after filing: a note of 0 Kč, *"Výdej
   200 Kč zamítnut až po uzávěrce, rozdíl se tím nemění."*
2. **Mirror difference not put into the drawer.** Only when the venue turned
   on "manko ze zrcadla vstupuje do uzávěrky": a zrcadlo manko raised expected
   cash. *"Manko ze zrcadla 500 Kč nedoplněné do kasy."* (or *"Přebytek ze
   zrcadla v kase navíc"*). It is not a correction and not revenue.
3. **Opening base missing from the count.** A shortfall where adding the
   window's base lands closer to expected. *"Základ 2 000 Kč nejspíš není v
   napočtené hotovosti."*

## B. Evidence-backed items (in this order)

4. **QR or meal vouchers deducted twice.** The terminal total entered as card
   already holds them: surplus of that amount. Detect: the "Dvojí odečet"
   finding of `analyze_closing`, terminal ≈ POS card + QR. *"Dvojí odečet QR
   380 Kč: karta v uzávěrce je celý terminál a QR je odečtené ještě jednou."*
5. **Terminal vs POS card.** Terminal above POS card: a card payment keyed as
   cash, shortfall of the gap; below: a cash payment keyed as card, surplus.
   Try POS card, card + QR, card + QR + vouchers, each with and without the
   card tip. *"Terminálem prošlo o 450 Kč víc, než pokladna vede jako karta;
   platba nejspíš markovaná jako hotovost."*
6. **Card tip paid out of the drawer.** Shortfall ≈ net card tip (after the
   venue's card-tip tax) while the "spropitné z kasy" rule is off. *"Spropitné
   kartou 320 Kč vyplacené z kasy; podnik nemá zapnuté pravidlo spropitné z
   kasy."*
7. **Fictitious-table cash.** A Foodora or Wolt table (paid by bank transfer) or
   an owner's table the till books as cash, not flagged: shortfall of its cash.
   *"Hotovost stolu Foodora 1 240 Kč pokladna vede jako hotovost, do kasy ale
   nepřišla."* Flagged and also retyped by hand: a surplus of the warning's
   amount, *"... je odečtená dvakrát, ručně i automaticky."*
8. **Own-drawer products' cash in this drawer.** Surplus exactly the cash of
   products tagged "mimo uzávěrku". *"Přebytek 860 Kč je přesně hotovost
   kavárenského koutku; nejspíš skončila v této kase."*
9. **Payment method not entered.** A configured method the POS shows but
   the closing lacks: shortfall. *"Stravenky 640 Kč v
   uzávěrce nejsou zadané, pokladna je vede."*
10. **Unrecorded payout.** A purchase, advance or refunded crate deposit with a
    receipt or note but no cash operation. *"Nezapsaný výdej:
    nákup na trhu 380 Kč podle účtenky z 10:15."*
11. **Unrecorded deposit** (change topped up): surplus. *"Vklad drobných
    1 000 Kč není zapsaný."*
12. **Write-off deduction not in the count.** The closer's chosen 30, 50 or
    100 % of write-offs' selling value raised expected cash. *"Odečet odpisů 50 %
    (210 Kč) zvyšuje odvod a v napočtené hotovosti nejspíš není."*
13. **Bill voided after payment, cash kept.** From `get_pos_voids_summary` or
    `list_cancelled_pos_bills`: a candidate for a surplus of that size. Voids
    never enter the equation. *"Účet 412 Kč
    stornovaný po zaplacení; pokud hotovost zůstala v kase, vysvětluje
    přebytek."*
14. **Window or sync gap.** Not an item to subtract, a stop; the surplus is not
    tips. *"Pokladna je načtená jen do 21:30, tržba je neúplná; rozdíl zatím
    nerozkládám."*
15. **One banknote or a few coins.** Remainder equal to one note (100, 200,
    500, 1 000, 2 000, 5 000 Kč): a candidate until the denomination count
    shows it. *"Zbytek 500 Kč odpovídá přesně jedné pětistovce; ověřte rozpis
    po nominálech."*
16. **Foreign currency or paper vouchers in the drawer.** An item only with
    the rate or count the closer recorded; otherwise a candidate.

## C. The remainder

Always with its size and direction: *"zbytek:
chybí v kase 40 Kč"* / *"zbytek: přebývá v kase 120 Kč"*. A surplus with no
other item is *"Přebývá v kase 340 Kč (spropitné)"*. Items that explain more
than the difference leave a remainder pointing the other way: *"navíc chybí /
přebývá v kase 60 Kč"*.

## D. The closer's explanation (closed set)

| Cause | Czech | Check first |
|---|---|---|
| `tip_in_cash` | spropitné vzaté nebo vyplacené z kasy | item 6, card tip from the POS |
| `card_terminal_mismatch` | terminál a pokladna nesedí | ask for the slip, items 4 and 5 |
| `wrong_change` | špatně vrácené | item 15, denomination count |
| `unrecorded_expense` | nezapsaný výdej | item 10, receipts and advances |
| `unknown` | neví | the standard order |

An optional note (up to 300 characters) is quoted as written. The manager's
notes (approval note, correction reason) are never flagged.
