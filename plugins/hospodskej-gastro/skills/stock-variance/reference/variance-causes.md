# Variance causes

Most common first. For each item, list the candidates whose direction fits,
with evidence for and against from data (against: the opposite finding) and the
cheapest check. **Theft is never a cause in this list or in any output, and no
person is named.** What no candidate explains stays a remainder with its size.

Direction: **M** = makes a manko, **P** = makes a přebytek.

1. **POS product sold with no recipe or link (M).** For: the shortfall ≈ units
   sold × the portion the drink or dish should take. Check: Sklad, the item's
   usage and its POS links. Fix: create the recipe or link.
2. **Wrong product → recipe or item mapping (M on one item, P on another).**
   A button, import or mirror pointing at the wrong item or recipe, a link to an
   archived item. For: an equal and opposite pair; the deduction's source product
   (the order line's product) is not the one expected. Check: the item's
   movements, which product each sale deduction names.
3. **Unit or portion conversion missing or wrong (M or P, often 10x or
   1000x).** Includes an invoice in cartons booked as pieces. For: the ratio of
   variance to sales is a round factor. Check: the item's unit, the link's
   portion, the invoice line. Never fix by guessing.
4. **Invoice not entered (P) or entered twice (M).** For: a delivery note or
   supplier statement without a received invoice in the window, or two receipts
   with the same number, total or date; a variance that is a whole number of
   packs. Check: `list_invoices` for the supplier and window, the delivery
   notes.
5. **Dobropis or return not entered (M).** Check: the supplier's credit notes in
   the window.
6. **Write-off not recorded (M).** For: no write-offs for the item at all in
   the window, a busy weekend. Check: ask the shift; the waste bin log if kept.
7. **Staff meals or owner use unrecorded (M).** For: manko on items staff
   typically eat or drink, no such write-offs in the window. Check: the venue's
   staff-meal rule.
8. **Recipe quantity, waste factor or yield wrong (M if understated, P if
   overstated).** For: a steady variance in one direction over several counts,
   proportional to the dish's sales. Check: weigh three portions on the next
   service.
9. **Over-portioning or free pouring (M).** The recipe is right, the hand is
   not. For: variance proportional to sales, steady across shifts. Check:
   jigger or scale for one service.
10. **Keg yield and line cleaning (M on draught).** For: a beer short by a
    steady share of what was poured, no yield set. See `kegs-and-yield.md`.
11. **Count error (M or P).** Wrong unit, a partial bottle estimated badly,
    stock missed or counted twice in a second location. For: a value 10x off, a
    jump that reverses on the next count. Check: recount that item only.
12. **Two packagings on one item (swings M and P).** For: corrections in both
    directions over several counts, a button whose portion matches a package.
    Fix: split the button off to an item of its own.
13. **Transfers not recorded (M at one place, P at the other).** Bar to
    kitchen, one venue to another. For: equal and opposite variances. Check:
    transfer movements; the other venue's count.
14. **Prep cooked without a record (M on raw, P on polotovar).** The prep task
    was not completed, so nothing moved. For: the pair, by weight roughly
    matching the recipe's yield. Check: the day's prep tasks.
15. **Timing (M or P).** For: a mid-service count, or a count time after the
    last synced sale. Fix: re-run on aligned windows, never adjust the figure.
16. **Sale deducted twice (P).** A POS that also writes its own stock log
    beside the order deduction. For: deductions per sale exactly double. Check:
    two deduction rows per bill line.

## Ranking an item's candidates

1. Structural causes (1 to 3, 12, 16) first: they invalidate the variance
   instead of explaining it.
2. Then documentary causes (4, 5, 13, 14).
3. Then recording habits (6, 7) and portioning (8, 9, 10).
4. Count error (11) and timing (15) whenever the shape fits (10x, reversal).

Each candidate is one line of Czech: cause, evidence, *"Proti:"*, *"Ověření:"*,
and how much it would explain.
