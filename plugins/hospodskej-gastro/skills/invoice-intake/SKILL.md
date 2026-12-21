---
name: invoice-intake
description: "Reads a supplier invoice in whatever shape it arrives (PDF, ISDOC XML, a phone photo, a forwarded e-mail) or from the Hospodskej connector, and turns it into an invoice record: every line mapped to a stock item, converted to the item's base unit only through a stated pack size, and priced per base unit. Runs the checks in code: duplicates, price changes against the last price actually paid, quantities against the order and delivery note, VAT arithmetic and the rounding line, credit notes linked to their original, deposits on crates and kegs kept out of goods cost, delivery temperature remarks and future dates. Every extracted field cites its file and page or line, and a number it cannot read is asked for again, never inferred. It writes nothing to stock: it hands over exactly what to match, create and approve in the Hospodskej app. Use when someone says \"zpracuj fakturu\", \"naskladni dodák\", \"proč je faktura dražší\", \"přišla faktura od Makra\", \"process this invoice\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_invoices, get_invoice, list_invoice_backlog, analyze_invoice_intake, list_suppliers, list_stock_items, get_stock_item, list_stock_counts and get_stock_count; receiving itself stays in the Hospodskej app. Without it, it reads the PDF, ISDOC file, photo or e-mail the user provides, plus a stock list export if given: mapping then proposes items from that list, and price history comes only from earlier invoice records."
---

# Invoice intake

A supplier invoice is where cost enters the venue. Get it wrong once and the
stock value, the food cost %, the zrcadlo and next week's order all inherit it.

The failures are mundane. A karton of six litres of milk is received as six
pieces, and the walk-in is off sixfold until the inventura. The same paper
invoice is photographed at 05:30 and 05:31 and received twice (a real
Hospodskej incident). Beef creeps up 12 % and nobody sees it because the total
looks like last week's. Crate deposits land in goods cost. An invoice that lay
in a drawer is received after the inventura counted its goods, and the beer is
on the books twice.

This skill reads, maps, converts and checks, then stops. **It never receives
anything into stock.** It hands the manager a short list of what to match,
create and approve, in the Hospodskej app or the venue's own stock system.

**Quick start**

→ Find the venue setup, the supplier list and any saved supplier mappings
→ Identify the document: type, supplier IČO, number, pages; one record per document
→ Extract the header and every line, each field with its source; unreadable means ask
→ Set aside what is not goods: deposits, freight, rounding
→ Map each line: supplier code, then approved mapping, then a proposed name match
→ Convert to the base unit only through a stated conversion; price per base unit
→ Run the checks in code and print the figures block
→ Reply with the Czech summary and decisions table; save the record
→ Hand over what to do in the Hospodskej app; nothing is written to stock

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): the supplier list with IČO, saved supplier mappings (`## Párování
dodavatelů`), any price-change threshold, and whether the venue receives
invoices in Hospodskej.

| Input | Source | Form |
|---|---|---|
| The document | User upload, a forwarded e-mail, or Hospodskej `get_invoice` | PDF (text or scan), ISDOC XML, phone photo, e-mail body with attachments |
| Invoices waiting | `list_invoice_backlog` (drafts not received, oldest first; unmatched lines; missing pack sizes), `list_invoices` | Connector |
| Intake patterns | `analyze_invoice_intake` (unmatched texts, pack anomalies, price jumps, duplicates) | Connector; a lead, not a finding |
| Supplier list | `list_suppliers`, setup | Connector or setup |
| Stock items | `list_stock_items`, `get_stock_item` (base unit, last and average purchase price) | Connector or stock export |
| Earlier invoices | Saved invoice records; `list_invoices` + `get_invoice` | Records |
| Order and delivery note | The `reorder` order snapshot, the sent order e-mail, a dodací list photo | Records or files |
| Stock counts after delivery | `list_stock_counts`, `get_stock_count` | Connector or count sheets |

## Workflow

### Step 1 — Identify the document

**One document is one record, and a two-page invoice is one document.** A
wholesaler's invoice often arrives as two photos: goods on page 1, totals and
returnable packaging on page 2. Read separately, page 2 becomes an invoice
with no goods. Join pages by supplier and number, in either order.

Name the type: faktura, dobropis (opravný daňový doklad), zálohová faktura (no
goods, nothing to receive), dodací list (quantities, often no prices) or a
hotovostní účtenka from the market. **The supplier is whoever the document's
IČO says**, not the e-mail sender. A forwarded e-mail's attachment is the
document; its body is context (*"chybí 2 kg plece, dobropis pošleme"*).

### Step 2 — Extract, with a source for every field

**Every field cites where it was read: file, page and line, the ISDOC
element, or the tool, invoice id and line number.** A number without a source
cannot be checked when the food cost looks wrong in March.

- **ISDOC**: read the XML itself: supplier IČO and DIČ, per line the
  supplier's item code, quantity with unit code, amount, VAT rate as stated.
  (Hospodskej's scan reads images and PDFs; ISDOC is read here directly.)
- **PDF**: the text layer when there is one, else read it as an image.
- **Hospodskej**: `get_invoice` gives each line with its matched item, how it
  was matched, pack size and received state. A low-confidence or `truncated`
  invoice may miss lines: compare the line sum with the total first.

**Unreadable is null, never inferred.** A blurred quantity, a price under a
thumb, a folded corner: the field is null, listed in `unreadable`, and the
reply asks once, plainly:

*"Řádek 4 (slanina) je na fotce rozmazaný, nečtu množství ani cenu. Vyfoťte
prosím fakturu znovu, zblízka, zřetelně a při dobrém světle, nebo mi napište,
co na řádku je."*

Never back-solve a missing number from the total. That hides exactly the error
the arithmetic check exists to catch.

### Step 3 — Set aside what is not goods

**Deposits, freight, rounding and fees never become goods cost.** Four crates
at 150 Kč would add 600 Kč to food cost and a stock item called "Přepravka".
These lines go to `non_goods_lines`; deposits are kept per packaging type,
issued and returned, so what the brewery owes back for empty kegs stays
visible. Hospodskej sets these lines aside and keeps no deposit balance, so the
record is where they stay visible.

### Step 4 — Map each line to a stock item

**The supplier's own item code first, then a mapping a person already
approved, then a proposed name match; a new item is proposed, never
created.** A code is the supplier's identity for a product; an approved
mapping is a decision already made; a name match is letters, not meaning, so
it waits for a yes, one line at a time:

*"Řádek 2 „VEPŘ.PLEC B.K.“ navrhuji spárovat s položkou Vepřová plec (shoda
názvu). Platí?"*

A "no" is a verdict: that line is never matched to that item again by name.
The full order of evidence, conflicts and the new-item proposal are in
`reference/line-mapping.md`.

### Step 5 — Convert to the base unit and price it

**A pack becomes base units only through a stated conversion.** Mass and
volume convert by themselves (g and kg, ml and l). Pieces, packs, kartony and
sudy need the size printed on the line (exactly one unambiguous size, such as
"KEG 50L"), a conversion saved with the approved mapping, or the pack stated on
the stock item. A multiplier like "10x100G" or "6X6" is asked about, not
multiplied. The price per base unit is the net line total divided by the base
quantity: the supplier's line total is the fixed point.

No conversion means no base quantity, no price per base unit, and a plain
question: *"Slanina: faktura v kartonech, sklad v kg, převod neuveden. Kolik
kg má jeden karton?"*

### Step 6 — Run the checks in code

**Every check runs in code and ends `ok`, `flag`, `cannot_check` or
`not_applicable`; a check that could not run is never reported as passed.**
The ten checks are in `reference/invoice-checks.md`: duplicate, price change
per base unit, quantity against order and delivery note, VAT arithmetic and
rounding, credit note link, deposits, delivery temperature and quality, future
date, unknown supplier, and double receipt (goods already counted or received
by hand on the kiosk). Every figure goes into the figures block.

Hospodskej warns about a repeated supplier and number on upload, refuses to
receive the second copy, and never receives by itself an invoice whose lines
rose over 8 % and added over 300 Kč. The skill reports every change and highlights those over the
venue's threshold (else Hospodskej's, labelled).

### Step 7 — Summarise and hand over

**The reply opens with one Czech line of counts, then only the lines someone
has to decide on.**

*"Řeznictví Horák FV-2026-1187 z 18. 12., 7 838,00 Kč s DPH: 1 položka
zdražila (hovězí zadní +11,6 %, na faktuře +372,00 Kč), 1 jednotka nesedí
(slanina v kartonech), 1 nová položka (špekáčky). Zálohy 600,00 Kč jsou mimo
zboží."*

Then a table of at most 12 rows, `Řádek | Položka | Co je potřeba | Kde`, and
the hand-over in the order the app needs it: match open lines on the invoice
card (a manual match teaches the supplier's wording), answer „Je to balení?“,
„Založit novou položku“ for a proposed item, and only then „Naskladnit“; or
„Schválit bez naskladnění“ when the goods were already received by hand or
counted. „Vzít zpět“ undoes a receipt until any of the goods are used. Without
Hospodskej, the same list is a příjemka draft for the venue's stock system.

## Approval gates

Per `../../shared/approval-gates.md`:

- **Receiving is the manager's.** The skill never says "naskladněno", only what
  to press and where.
- **A mapping or conversion is saved only after a yes** to the rule shown with
  its example, one at a time. A new item is a proposal; the manager creates it.
- **Duplicates are never resolved silently**: both shown, one proposed, wait.
- **Anything to the supplier** is a draft a person sends.
- The record's `approved_by` is asked, never taken from the account.

## Output

Per `../../shared/replies.md`: the summary line, a freshness line (*"Faktura
z PDF z 18. 12.; srovnávací ceny do 4. 12.; inventura 30. 11."*), the
decisions table, the hand-over and the figures block; never the raw record.
Saved: the record per `../../shared/contracts/invoice-record.md` as
`invoice-records/<dodavatel>-<cislo>.yaml`, and on request
`prijemka-<dodavatel>-<cislo>.xlsx`. A question to the supplier sits in its
own block, re-read alone before it is shown (no other supplier, no food cost,
no internal notes):

```
=== DOTAZ DODAVATELI — K ODESLÁNÍ — Řeznictví Horák ===
Dobrý den, na faktuře FV-2026-1187 z 18. 12. je slanina 2 KRT.
Kolik kg obsahuje jeden karton? Děkujeme, Bistro U Lípy
=== KONEC ===
```

## Edge cases and failure modes

- **The same invoice photographed twice a minute apart**: duplicate by IČO and
  number; both shown, keep the first, the second is not received.
- **Number or supplier unreadable on a photo**: Hospodskej's duplicate guard
  cannot work without them; the total-and-date check is the only defence.
- **A price halves overnight**: usually a pack change (1 kg became 500 g).
- **A substitution** (Gambrinus delivered for Pilsner, another brand of
  mozzarella): a different code is a different item; never mapped to the
  ordered one silently.
- **A credit note for spoiled salmon whose original is not found**: recorded
  with `found: false`, never netted against another invoice.
- **A handwritten market receipt with no IČO**: `cash_receipt`, supplier
  `neuvedeno`, duplicate check on total and date.
- **A wine invoice in EUR**: no conversion; compared only with EUR history.
- **The inventura counted the goods before the invoice was entered**:
  Hospodskej asks whether to receive anyway or only account for it. Hand over
  that question; do not answer it.
- **A keg line "PILSNER KEG 50L" in ks against beer kept in litres**: 50 l per
  keg from the single size on the line; the keg deposit goes to
  `non_goods_lines`.
- **"Faktura v příloze" with no attachment**: nothing to read; say so and ask.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Reads the files given. Mapping proposes items from a stock export or the setup; without either, every line is `unmatched` with a proposed item name |
| Stock list | Only saved mappings match; prices per unit only for lines printed in kg, l or ks |
| Earlier invoices | Price check `cannot_check`, *"bez předchozího nákupu"*; the record becomes the first baseline |
| Order or delivery note | Quantity check `cannot_check`, never `ok` |
| Stock counts | Double-receipt check `cannot_check`; the hand-over asks whether the goods were already counted |
| Code execution | *"Spočítáno čtením, ne výpočtem, ověřte."* Figures block kept |
| A readable image | Ask for a better photo; nothing is extracted from guesses |

## Chain position

Not in a numbered chain. Hands over `../../shared/contracts/invoice-record.md`:
`stock-variance` reads purchases in the window, `recipe-costing` prices
actually paid, `reorder` pack sizes and the delivery check, `supplier-sourcing`
the incumbent's price (internal only).

## Reference files

| File | Load when |
|---|---|
| `reference/line-mapping.md` | Steps 4 and 5, always: evidence order, conversions, new-item proposals, saving a mapping |
| `reference/invoice-checks.md` | Step 6, always, before any figure |
| `../../shared/contracts/invoice-record.md` | Before saving the record |
| `../../shared/absent-is-not-zero.md` | Steps 2 and 5: unreadable fields, units |
| `../../shared/computed-figures.md` | Step 6: the figures block |
| `../../shared/replies.md` | Step 7: summary, outbound block |
