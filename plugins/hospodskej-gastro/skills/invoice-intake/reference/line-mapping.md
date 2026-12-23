# Line mapping: invoice line to stock item

Steps 4 and 5 of `invoice-intake`.

## Order of evidence

Stop at the first rank that answers. A lower rank never overrules a higher one.

| Rank | Evidence | `match_state` |
|---|---|---|
| 1 | The supplier's own item code (article number, ISDOC seller's item id) or an EAN on the line, matched to the code saved on an item for this supplier | `confirmed` |
| 2 | A mapping a person already approved: this supplier + this wording = this item | `confirmed` |
| 3 | A name match against the venue's own stock items. Letters are not meaning: "Brie" scores well against "Brazil Cerrado 1kg" | `proposed` |
| none | Nothing fits | `unmatched` or `new_item_proposed` |

The supplier is compared by `supplier.key`; the wording casefolded with spaces
collapsed, its code included.

**A rejection is a verdict.** A line text the manager rejected for an item is
never proposed for it again by name; only rank 1 or a new approved mapping can
change that.

**A code that contradicts its name is a conflict, not a match.** Code 2104 is
saved for Hovězí zadní and the line reads "2104 KUŘECÍ PRSA": state it as
`proposed` with both readings and ask.

**A different brand is a different item.** Gambrinus delivered for Pilsner is
flagged `substitution`, never mapped to the ordered item.

### How Hospodskej does it

On a **draft** invoice, matches made by its model or by name are proposals for
this skill; barcode, learned wording ("alias") and manual matches are confirmed.
On a received invoice every matched line is confirmed.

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
kept in l), and a count item whose pack is counted in its own unit ("1 ks" of a
carton of 1000 sugar sachets against sachets kept in ks).

**Pricing**: the factor multiplies the quantity; the price per base unit is
the **net line total divided by the base quantity**, never the rounded unit
price.

| Line | Item unit | Factor and source | Base quantity | Price per base unit, bez DPH |
|---|---|---|---|---|
| "PILSNER URQUELL KEG 50L" 2 ks, 4 900,00 | l | 50, line text | 100 l | 49,00 Kč/l |
| "SLANINA KRT" 2 KRT, 1 280,00 | kg | none | unknown | *jednotka nesedí*, ask |

## Proposing a new item

When no item fits, propose one and stop:

- **Name**: the line text without the supplier's code and packaging noise
  ("VAK.BAL.", "CHL.", "KRT"), capitals tamed.
- **Base unit**: l or kg when the line states one unambiguous size, else ks.
- **Conversion** (only from the sources above, or the question to ask),
  **supplier** and, if obvious, the category.
- **Check first** that no active item already has that name: Hospodskej refuses
  a duplicate, and the line belongs to the existing item.

*"Řádek 3 „ŠPEKÁČKY 10x100G“ nemá položku. Navrhuji novou položku Špekáčky,
jednotka kg, 1 balení = 10 × 100 g = 1 kg. Potvrdíte velikost balení? Položku
pak založíte na kartě faktury tlačítkem „Založit novou položku“."*

The skill never creates the item; that button also matches the line and learns
the wording.

## Saving a mapping

A mapping or conversion becomes a rule only after the manager saw it with an
example and said yes, one at a time:

*"Uložím: Řeznictví Horák, „2104 HOVĚZÍ ZADNÍ VAK. CHL.“ = Hovězí zadní (kg).
Příště se spáruje samo. Uložit?"*

- **File mode**: a table in the venue setup under `## Párování dodavatelů`:
  `Dodavatel (IČO) | Kód nebo znění | Položka | Převod | Schválil | Datum`.
- **With Hospodskej**: the connector cannot write it. Hand over where to teach
  it: the manual match on the invoice card, or „Jak se jmenuje u dodavatele“ on
  the item card.
- **A wording already mapped to another item** is moved only on an explicit
  yes that names both items.
