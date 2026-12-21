# Variance causes

Ranked by how often they explain a variance in real venues, most common
first. For each item, list the candidates whose direction fits, give the
evidence for and against from data, and the cheapest check. **Theft is never
a cause in this list or in any output, and no person is named.** What no
candidate explains stays a remainder with its size.

Direction: **M** = makes a manko (less on the shelf than expected), **P** =
makes a přebytek.

1. **POS product sold with no recipe or link (M).** The sale deducted
   nothing. For: the product sold in the window, no recipe or direct link,
   the shortfall ≈ units sold × the portion the drink or dish should take.
   Against: every product using the item has a recipe. Check: Sklad, the
   item's usage and its POS links. Fix: create the recipe or link.
2. **Wrong product → recipe or item mapping (M on one item, P on another).**
   A button linked to the wrong item, an import or mirror that mapped a
   product to the wrong recipe, a link to an archived item nobody counts.
   For: an equal and opposite pair; the deduction's source product (the order
   line's product) is not the one expected. Against: the pair does not net.
   Check: the item's movements, which product each sale deduction names.
3. **Unit or portion conversion missing or wrong (M or P, often 10x or
   1000x).** A shot linked with portion 1 on a litre item, a recipe line in g
   against a ks item (skipped at sale, so nothing deducted), an invoice in
   cartons booked as pieces. For: the ratio of variance to sales is a round
   factor. Against: conversions stated on item and invoice line. Check: the
   item's unit, the link's portion, the invoice line. Never fix by guessing.
4. **Invoice not entered (P) or entered twice (M).** Goods on the shelf that
   were never received in stock read as přebytek; a delivery booked twice
   reads as manko. For: a delivery note or supplier statement without a
   received invoice in the window, or two receipts with the same number,
   total or date; a variance that is a whole number of packs. Against: every
   delivery matched; a variance that is no multiple of the pack. Check:
   `list_invoices` for the supplier and window, the delivery notes.
5. **Dobropis or return not entered (M).** Goods went back to the supplier
   but stock still counts them as received. Check: credit notes from the
   supplier in the window.
6. **Write-off not recorded (M).** Broken glass, spoiled cream, a dropped
   tray. For: no write-offs for the item at all in the window (absence is a
   finding, not good news), a busy weekend. Against: regular write-offs with
   notes. Check: ask the shift; look at the waste bin log if the venue keeps
   one.
7. **Staff meals or owner use unrecorded (M).** Personální strava and the
   owner's consumption are stock out at cost with a note. For: manko on
   items staff typically eat or drink (coffee, soft drinks, schnitzel), no
   such write-offs in the window. Check: the venue's staff-meal rule.
8. **Recipe quantity or yield wrong (M if understated, P if overstated).**
   The recipe says 150 g of beef, the cooks portion 180 g; or a waste factor
   left out. For: a steady variance in one direction over several counts,
   proportional to the dish's sales. Against: weighed portions match. Check:
   weigh three portions on the next service.
9. **Over-portioning or free pouring (M).** Generous scoops, a 5 cl "4 cl".
   For: variance proportional to sales, steady across shifts. Check: jigger
   or scale for one service. Distinct from 8: the recipe is right, the hand
   is not.
10. **Keg yield and line cleaning (M on draught).** Foam, the last litre,
    flushing the lines. For: a beer short by a steady share of what was
    poured, no yield set. Against: the venue's measured yield is set and
    applied. See `kegs-and-yield.md`.
11. **Count error (M or P).** Wrong unit (ml on a litre item, pieces counted
    as cartons), a partial bottle estimated badly, stock counted in the wrong
    location or missed in a second one (cellar and bar). For: a value 10x
    off, a jump that reverses on the next count. Check: recount that item
    only.
12. **Two packagings on one item (swings M and P).** A 0,2 l can and a
    0,75 l bottle, or a glass and a lahvička, on one stock item, counted one
    way one night and another way the next. For: corrections in both
    directions over several counts, a button whose portion matches a package.
    Fix: split the button off to an item of its own.
13. **Transfers not recorded (M at one place, P at the other).** Bar to
    kitchen (wine for sauce, cream for coffee), one venue to another. For:
    equal and opposite variances. Check: transfer movements; the other venue's
    count (the connector reads one venue).
14. **Prep cooked without a record (M on raw, P on polotovar).** Beef left
    the shelf, the cooked beef has no production because the prep task was
    not completed. For: the pair, by weight roughly matching the recipe's
    yield. Check: the day's prep tasks.
15. **Timing (M or P).** The count was taken mid-service, or the POS had not
    synced the last sales. For: the count time against the last synced sale.
    Fix: re-run on aligned windows, never adjust the figure.
16. **Sale deducted twice (P).** A POS that also writes its own stock log
    beside the order deduction, so the book drops twice per pour. For:
    deductions per sale exactly double. Check: two deduction rows per bill
    line.

## Ranking an item's candidates

1. Structural causes (1 to 3, 12, 16) first: one of them invalidates the
   variance instead of explaining it.
2. Then documentary causes (4, 5, 13, 14): a missing paper is cheap to find.
3. Then recording habits (6, 7) and portioning (8, 9, 10).
4. Count error (11) and timing (15) whenever the shape fits (10x, reversal).

Each candidate is written as one line of Czech:
*"2) Odpis nezapsaný: v okně žádný odpis smetany, víkend s 2 akcemi. Proti:
nic. Ověření: zeptat se směny. Vysvětlilo by až 1,5 l."*
