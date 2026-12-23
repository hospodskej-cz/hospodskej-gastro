# Mismatch classes

Every unmatched record goes into exactly one class, reported under its Czech name
in its own block. **Order of work: window first, then key shape, then genuinely
one-sided records**: a window gap manufactures mismatches on every key at once.

## `window`: Jiné období zdrojů

Any activity row outside the overlap is this class and no other. **No automatic
fix**: narrow to the overlap (dates named) or wait and re-run. A terminal that
settles by calendar day against a POS that books by business day is a standing
difference: re-assign terminal rows with the boundary and say so.

## `name_drift`: Jiný název téhož produktu

Ladder rungs 1 to 5 give one unique match. **Fix**: a proposed rule with both
spellings, the rung and the rows. A happy-hour PLU (`Pilsner 0,5 HH`) sharing the
recipe is a second product, not drift.

## `no_recipe`: Produkt bez receptury

A product sold and nothing left stock, because no recipe links it: **the most
common cause of stock variance**. Detected when a sold product matches no recipe
at any rung and no `consume` movement references it (`order:<bill>:<product>`).
**No automatic fix**: list products, quantity sold and revenue, by quantity; the
manager writes the recipes. Never guess what a recipe would have deducted.

**A deduction from the wrong stock item belongs here too** (`Rum 4cl` deducting
gin). Report product, recipe and deduction rows; the deduction's source is the
order line's product, so check the mapping before anyone blames the bar.

## `unit_no_conversion`: Chybí převod jednotek

Mass (`g`, `kg`) and volume (`ml`, `l`) convert by definition; counted units
(`ks`, `bal`, `karton`, `sud`) never do. **Fix only from a document**: the line
reads `karton 6×1 l`, so propose `1 karton = 6 l` citing that line. Otherwise ask
and leave the figure out, per `../../../shared/absent-is-not-zero.md`.

## `supplier_drift`: Jiný název téhož dodavatele

One IČO, several spellings: a proposed rule on the IČO, with the stock catalogue's
name for display; every spelling is kept. **The reverse is not drift**: one name
with two IČOs is two companies (a brewery and its distributor), a question.

## `duplicate`: Dvakrát nahraný záznam

A key repeats at its grain (`invoice_key`; `bill_key` + `line_no`): an invoice
scanned twice, a POS day exported twice. A split bill and a dobropis are not.
**Never automatic, never summed, never the larger picked**: both rows in full,
with sources, and the question which is real.

## `vat_basis_mix`: Smíchané ceny s DPH a bez DPH

**No automatic fix**: ask which column is which, or who knows (the accountant).
Never derive one basis from the other without a stated rate.

## `partial_source`: Chybí část zdroje

A till, drawer or terminal seen elsewhere has no rows. **No fix**: *"2 ze 3
pokladen"*, the missing one named. Never scaled up, never averaged in.

## `orphan`: Záznam bez protějšku

A well-formed key with no partner anywhere, for example a sale of an unknown PLU.
**No automatic fix**: reported with dates and amounts and the explanation the
evidence supports.

## Not a mismatch: one-sided and fine

A stock item not moved in the window: `join_status: one_sided`, listed, never
alarmed. **Unless another source contradicts it**: an item with no receipt
movement but an invoice line in the window carries `contradicted_by` naming that
invoice.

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

Questions with no automatic fix are listed separately, never folded into this
block; approving it answers none of them.
