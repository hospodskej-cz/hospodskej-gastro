# Mismatch classes

Load this when classifying join failures.

**A count is not a finding.** "35 položek nesedí" tells a manager nothing; "35
prodaných položek jsou koktejly zavedené 1. 12., které nemají recepturu" tells
them which recipes to write. Every unmatched record goes into exactly one class,
reported in its own block with the count and example rows. **Order of work:
window first, then key shape, then genuinely one-sided records**: a window gap
manufactures mismatches on every key at once.

| Code | Plain name in the report | Automatic fix? |
|---|---|---|
| `window` | Jiné období zdrojů | No: narrow or wait |
| `name_drift` | Jiný název téhož produktu | Proposed rule |
| `no_recipe` | Produkt bez receptury | No |
| `unit_no_conversion` | Chybí převod jednotek | Only if a document states it |
| `supplier_drift` | Jiný název téhož dodavatele | Proposed rule, on IČO |
| `duplicate` | Dvakrát nahraný záznam | Never |
| `vat_basis_mix` | Smíchané ceny s DPH a bez DPH | No |
| `partial_source` | Chybí část zdroje | No |
| `orphan` | Záznam bez protějšku | No |

## window (checked first)

The POS export covers business days 18.-19. 12.; the terminal statement stops at
23:59 on the 19th, so Friday's after-midnight bills have no card partner. Any
activity row outside the overlap is this class and no other. **Exactly two
choices**: narrow to the overlap (dates named) or wait and re-run. A terminal that
settles by calendar day against a POS that books by business day is a standing
difference: re-assign terminal rows with the boundary and say so.

## name_drift: POS against recipe

`Pilsner 0,5` in the POS, `Plzeň 12° 0,5 l` on the recipe; `Kofola 0,3` renamed
`Kofola točená 0,3` mid-window. Ladder rungs 1 to 5 give one unique match. **Fix**:
the rule, both spellings, the rung, the rows, and *"N řádků by se spárovalo"*;
rows wait as `proposed_normalization`. A happy-hour PLU (`Pilsner 0,5 HH`) sharing
the recipe is a second product, not drift.

## no_recipe: product with no recipe (one-sided)

A product sold and nothing left stock, because no recipe links it. **The most
common cause of stock variance**: twelve Aperol Spritz sold, the bottle never
deducted, the bar looks short. Detected when a sold product matches no recipe at
any rung and no `consume` movement references it (`order:<bill>:<product>`).
**No automatic fix**: list products, quantity sold and revenue, by quantity; the
manager writes the recipes. Never guess what a recipe would have deducted.

**The mirror case lives here too**: a deduction hitting the wrong stock item
because a mirror or import mapped the product to the wrong recipe (`Rum 4cl`
deducting gin). Report product, recipe and deduction rows; the deduction's source
is the order line's product, so check the mapping before anyone blames the bar.

## unit_no_conversion

The invoice says `karton`, the stock item is in `l`; the recipe says `porce`, the
item is in `kg`. Mass (`g`, `kg`) and volume (`ml`, `l`) convert by definition;
counted units (`ks`, `bal`, `karton`, `sud`) never do. **Fix only from a
document**: the line reads `karton 6×1 l`, so propose `1 karton = 6 l` citing that
line. Otherwise ask and leave the figure out: *"jednotka nesedí: faktura v
kartonech, sklad v litrech, převod neuveden"*.

## supplier_drift

One IČO, three spellings: join on the IČO, propose the stock catalogue's name for
display, keep every spelling. **The reverse is not drift**: one name with two
IČOs is two companies (a brewery and its distributor), a question.

## duplicate

The same paper invoice scanned twice a minute apart and stock received twice (a
real Hospodskej incident); the same POS day exported twice under two file names.
A key repeats at its grain (`invoice_key`; `bill_key` + `line_no`). A split bill
and a dobropis are not duplicates. **Never automatic, never summed, never the
larger picked**: both rows in full, with sources, and the question which is real.

## vat_basis_mix

Drinks with VAT and food without in one export; an accountant's net totals beside
POS gross. **No automatic fix**: ask which column is which, or who knows (the
accountant). Never derive one basis from the other without a stated rate.

## partial_source

Two of three tills exported; the terrace drawer never closed; the second terminal
missing from the statement. A till, drawer or terminal seen elsewhere has no rows.
**No fix**: *"2 ze 3 pokladen"*, the missing one named. Never scaled up, never
averaged in.

## orphan

A well-formed key with no partner anywhere: an invoice line for an item not in
the catalogue, a sale of an unknown PLU, a payment for a bill with no lines.
Reported with dates and amounts and the explanation the evidence supports (new
item never set up, deleted product, a missed window gap).

## Not a mismatch: one-sided and fine

A stock item not moved in the window, a recipe for a dish off the menu:
`join_status: one_sided`, listed, never alarmed. **Unless another source
contradicts it**: an item with no receipt movement but an invoice line received in
the window carries `contradicted_by` naming that invoice.

## The decision block

Each proposal awaiting a yes leads the reply and the report:

```
**ČEKÁ NA ROZHODNUTÍ**
Párování „Pilsner 0,5“ (pokladna) = „Plzeň 12° 0,5 l“ (receptura)
Proč: stejný produkt po sjednocení diakritiky a zápisu velikosti (příčky 3 a 5).
Dotkne se: 214 řádků účtenek, 18.-19. 12., 428 ks.
Ano: řádky se spárují s recepturou a pivo vstoupí do vyhodnocení skladu.
Ne: zůstanou nespárované a pivo se do rozdílu skladu nepočítá.
Odpovězte „ano n-03“ nebo „ne n-03“.
```

Questions with no automatic fix (duplicates, orphans, products with no recipe,
missing conversions) are listed separately and never folded into this block;
approving it answers none of them.
