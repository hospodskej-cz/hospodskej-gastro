# Line mapping: invoice line to stock item

Steps 4 and 5 of `invoice-intake`. Which stock item a line is, how many base
units it delivers, and what one base unit cost.

## Order of evidence

Stop at the first rank that answers. Never let a lower rank overrule a higher
one.

| Rank | Evidence | Resulting `match_state` | Why it ranks here |
|---|---|---|---|
| 1 | The supplier's own item code (article number, ISDOC seller's item id) or an EAN on the line, matched to the code saved on an item for this supplier | `confirmed` | A code is the supplier's identity for the product. Names get abbreviated and reworded; codes rarely change |
| 2 | A mapping a person already approved: this supplier + this wording = this item | `confirmed` | The question was already answered once. Asking again wastes the manager's evening |
| 3 | A name match against the venue's own stock items | `proposed` | Letters are not meaning. "Brie" scores well against "Brazil Cerrado 1kg"; a pork rib called "SPECIÁL" once matched a beer called "Speciál" |
| none | Nothing fits | `unmatched` or `new_item_proposed` | |

**The supplier is compared by its key**: letters and digits, casefolded, legal
form dropped, so `DOBRO, spol. s r. o.` and `DOBRO s.r.o.` are one supplier.
The wording is compared casefolded with spaces collapsed; the code stays part
of it.

**A rejection is a verdict.** When the manager says a proposed item is wrong,
that line text is never proposed for that item again by name. Only rank 1 or a
new approved mapping can change it.

**A code that contradicts its name is a conflict, not a match.** Code 2104 is
saved for Hovězí zadní and the line reads "2104 KUŘECÍ PRSA": the supplier
reused or mistyped a code. State it as `proposed` with both readings and ask.

**A different brand is a different item.** Gambrinus delivered for Pilsner is
a substitution, flagged `substitution`; never mapped to the ordered item to
make the order "match".

### How Hospodskej does it

Hospodskej matches by barcode, then the learned supplier wording (the
"alias"), then a model choosing from the venue's own catalogue ("maybe" is
discarded), then trigram similarity, then by hand. The supplier's code is part
of the learned wording, not a separate field. On a **draft** invoice its model
and name matches are proposals for this skill; on a received invoice every
matched line counts as confirmed.

## Pack unit to base unit

Stop at the first source that answers. Never guess past the list.

1. **The units convert by themselves**: g and kg, ml and l.
2. **A conversion a person entered for this line.**
3. **A conversion saved with the approved mapping** for this supplier wording.
4. **The size printed in the line text, only when there is exactly one
   unambiguous size**: "1l", "0,5L", "250ML", "2,5kg", "KEG 50L". A count joined
   to a size by a slash is a count: "24/0,33L" on a line in bal is 24 pieces of
   0,33 l.
5. **The pack size stated on the stock item.**

**Asked, never computed**: multipliers ("20x150g", "6X6"), size classes
("2,5/6 5KG"), two sizes on one line, a size of the wrong kind (kg on an item
kept in l), and a count item whose pack is counted in its own unit: "1 ks" of a
carton of 1000 sugar sachets against sachets kept in ks is not one sachet, and
only a person knows how many are inside.

**Pricing**: the factor multiplies the quantity; the price per base unit is
the **net line total divided by the base quantity**. The supplier's line total
is the fixed point, so a rounded unit price on the invoice never drifts into
the cost.

| Line | Item unit | Factor and source | Base quantity | Price per base unit, bez DPH |
|---|---|---|---|---|
| "MLÉKO PLNOTUČNÉ 1L" 12 ks, 318,00 | l | 1, line text | 12 l | 26,50 Kč/l |
| "PILSNER URQUELL KEG 50L" 2 ks, 4 900,00 | l | 50, line text | 100 l | 49,00 Kč/l |
| "SMETANA 31% 250ML" 6 ks, 149,40 | l | 0,25, line text | 1,5 l | 99,60 Kč/l |
| "COLA 24/0,33L" 2 bal, 778,00 | ks | 24, line text | 48 ks | 16,21 Kč/ks |
| "ŠPEKÁČKY 10x100G" 3 bal, 567,00 | (new) | none: multiplier | unknown | unknown, ask |
| "SLANINA KRT" 2 KRT, 1 280,00 | kg | none | unknown | *jednotka nesedí*, ask |

## Proposing a new item

When no item fits, propose one and stop:

- **Name**: the line text without the supplier's code and packaging noise
  ("VAK.BAL.", "CHL.", "KRT"), capitals tamed: "3301 ŠPEKÁČKY 10x100G" becomes
  "Špekáčky".
- **Base unit**: l or kg when the line states one unambiguous size, else ks.
- **Conversion**: only from the sources above, or the question to ask.
- **Supplier** and, if obvious, the category.
- **Check first** that no active item already has that name. Hospodskej
  refuses a duplicate name and the line should be matched to the existing item.

*"Řádek 3 „ŠPEKÁČKY 10x100G“ nemá položku. Navrhuji novou položku Špekáčky,
jednotka kg, 1 balení = 10 × 100 g = 1 kg. Potvrdíte velikost balení? Položku
pak založíte na kartě faktury tlačítkem „Založit novou položku“."*

The skill never creates the item. In Hospodskej, „Založit novou položku“ on
the invoice card creates it, matches the line and learns the wording in one
step.

## Saving a mapping

A mapping or conversion becomes a rule only after the manager saw it with an
example and said yes, one at a time (`../../../shared/approval-gates.md`,
saved rules):

*"Uložím: Řeznictví Horák, „2104 HOVĚZÍ ZADNÍ VAK. CHL.“ = Hovězí zadní (kg).
Příště se spáruje samo. Uložit?"*

- **File mode**: a table in the venue setup under `## Párování dodavatelů`:
  `Dodavatel (IČO) | Kód nebo znění | Položka | Převod | Schválil | Datum`.
- **With Hospodskej**: the rule lives in the app. Hand over where to teach it
  (the manual match on the invoice card, or „Jak se jmenuje u dodavatele“ on
  the item card); the connector cannot write it.
- **A wording already mapped to another item** is moved only on an explicit
  yes that names both items, never silently.
