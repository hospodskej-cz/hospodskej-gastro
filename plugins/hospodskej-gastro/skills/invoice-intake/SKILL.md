---
name: invoice-intake
description: "Reads a supplier invoice in whatever shape it arrives (PDF, ISDOC XML, a phone photo, a forwarded e-mail) or from the Hospodskej connector, and turns it into an invoice record: every line mapped to a stock item, converted to the item's base unit only through a stated pack size, and priced per base unit. Runs the checks in code: duplicates, price changes against the last price actually paid, quantities against the order and delivery note, VAT arithmetic and the rounding line, credit notes linked to their original, deposits on crates and kegs kept out of goods cost, delivery temperature remarks and future dates. Every extracted field cites its file and page or line, and a number it cannot read is asked for again, never inferred. It writes nothing to stock: it hands over exactly what to match, create and approve in the Hospodskej app. Use when someone says \"zpracuj fakturu\", \"naskladni dodák\", \"proč je faktura dražší\", \"přišla faktura od Makra\", \"process this invoice\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_invoices, get_invoice, list_invoice_backlog, analyze_invoice_intake, list_suppliers, list_stock_items, get_stock_item, list_stock_counts and get_stock_count; receiving itself stays in the Hospodskej app. Without it, it reads the PDF, ISDOC file, photo or e-mail the user provides, plus a stock list export if given: mapping then proposes items from that list, and price history comes only from earlier invoice records."
---

# Invoice intake

The skill reads, maps, converts and checks a supplier invoice, then hands the
manager a short list of what to match, create and approve. **It never receives
anything into stock.**

**Quick start**

→ Find the venue setup, the supplier list and saved supplier mappings
→ One record per document; every field with its source; unreadable means ask
→ Set aside deposits and freight; map, convert and price each line
→ Run the checks in code and print the figures block
→ Reply with the Czech summary, decisions table and hand-over; save the record

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): the supplier list with IČO, saved supplier mappings (`## Párování
dodavatelů`), and whether the venue receives invoices in Hospodskej.

| Input | Source |
|---|---|
| The document: PDF, ISDOC XML, phone photo, e-mail with attachments | User upload, or Hospodskej `get_invoice` |
| Invoices waiting | `list_invoice_backlog` (drafts not received, oldest first; unmatched lines; missing pack sizes), `list_invoices`; `analyze_invoice_intake` as a lead, not a finding |
| Suppliers, stock items | `list_suppliers`, setup; `list_stock_items`, `get_stock_item`, or a stock export |
| Earlier invoices | Saved invoice records; `list_invoices` + `get_invoice` |
| Order and delivery note | The `reorder` snapshot, the sent order e-mail, a dodací list photo |
| Stock counts after delivery | `list_stock_counts`, `get_stock_count`, or count sheets |

## Workflow

### Step 1 — Identify the document

**One document is one record, and a two-page invoice is one document**: join
pages by supplier and number, in either order. Name the type: faktura, dobropis
(opravný daňový doklad), zálohová faktura (no goods, nothing to receive),
dodací list or hotovostní účtenka. **The supplier is whoever the document's IČO
says**, not the e-mail sender. An e-mail's attachment is the document; its body
is context (*"chybí 2 kg plece, dobropis pošleme"*).

### Step 2 — Extract, with a source for every field

**Every field cites where it was read: file, page and line, the ISDOC
element, or the tool, invoice id and line number.**

- **ISDOC**: read the XML itself, including the supplier's item code, unit code
  and VAT rate as stated.
- **Hospodskej**: a low-confidence or `truncated` invoice from `get_invoice` may
  miss lines: compare the line sum with the total first.

**Unreadable is null, never inferred** and never back-solved from the total
(`../../shared/absent-is-not-zero.md`). The field goes to `unreadable` and the
reply asks once:

*"Řádek 4 (slanina) je na fotce rozmazaný, nečtu množství ani cenu. Vyfoťte
prosím fakturu znovu, zblízka, zřetelně a při dobrém světle, nebo mi napište,
co na řádku je."*

### Step 3 — Set aside what is not goods

**Deposits, rounding and fees never become goods cost, and freight only when
the setup says so** (`reference/invoice-checks.md`). They go to
`non_goods_lines`; deposits are kept per packaging type, issued and returned.

### Step 4 — Map each line to a stock item

**The supplier's own item code first, then a mapping a person already
approved, then a proposed name match; a new item is proposed, never
created** (`reference/line-mapping.md`). A name match waits for a yes, one line
at a time:

*"Řádek 2 „VEPŘ.PLEC B.K.“ navrhuji spárovat s položkou Vepřová plec (shoda
názvu). Platí?"*

### Step 5 — Convert to the base unit and price it

**A pack becomes base units only through a stated conversion**
(`reference/line-mapping.md`). Without one there is no base quantity and no
price per base unit, only a question: *"Slanina: faktura v kartonech, sklad v
kg, převod neuveden. Kolik kg má jeden karton?"*

### Step 6 — Run the checks in code

**Run the ten checks in `reference/invoice-checks.md`, with a figures block
(`../../shared/computed-figures.md`); a check that could not run is never
reported as passed.** Every price change is reported; those over the threshold
are highlighted.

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

Per `../../shared/approval-gates.md`. **Receiving is the manager's**: never say
"naskladněno", only what to press and where. **A mapping or conversion is saved
only after a yes** to the rule shown with its example, one at a time.

## Output

Per `../../shared/replies.md`: the summary line, a freshness line (*"Faktura
z PDF z 18. 12.; srovnávací ceny do 4. 12.; inventura 30. 11."*), the
decisions table, the hand-over and the figures block. Saved: the record per
`../../shared/contracts/invoice-record.md` as
`report-output/records/invoice/<dodavatel>-<cislo>.yaml`, and on request
`prijemka-<dodavatel>-<cislo>.xlsx`. A question to the supplier is a draft in
its own block, checked for other suppliers, food cost and internal notes:

```
=== DOTAZ DODAVATELI — K ODESLÁNÍ — Řeznictví Horák ===
Dobrý den, na faktuře FV-2026-1187 z 18. 12. je slanina 2 KRT.
Kolik kg obsahuje jeden karton? Děkujeme, Bistro U Lípy
=== KONEC ===
```

## Edge cases and failure modes

- **A handwritten market receipt with no IČO**: `cash_receipt`, supplier
  `neuvedeno`, duplicate check on total and date.
- **An invoice in EUR**: not converted; compared only with EUR history.
- **"Faktura v příloze" with no attachment**: nothing to read; say so and ask.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Reads the files given; items are proposed from a stock export or the setup |
| Stock list | Only saved mappings match, other lines are `unmatched` with a proposed item name; prices per unit only for lines printed in kg, l or ks |
| Earlier invoices | Price check `cannot_check`, *"bez předchozího nákupu"*; the record becomes the first baseline |

## Chain position

Not in a numbered chain. The record's consumers are listed in its contract.

## Reference files

| File | Load when |
|---|---|
| `reference/line-mapping.md` | Steps 4 and 5, always |
| `reference/invoice-checks.md` | Step 6, always |
| `../../shared/contracts/invoice-record.md` | Before saving the record |
