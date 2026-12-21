# Invoice checks

Step 6 of `invoice-intake`. Ten checks, all **run in code over the extracted
record**, each ending `ok`, `flag`, `cannot_check` (with the reason) or
`not_applicable`. A check that did not run is never `ok`. Every number a check
prints goes into the figures block (`../../../shared/computed-figures.md`).

## 1. Duplicate

- **Hard match**: same supplier IČO (or supplier key when no IČO was read),
  same normalised invoice number, same document type. A credit note sharing a
  number with an invoice is not a duplicate.
- **Soft match**: same supplier, same gross total, same issue date, different
  number. A retyped number or a photo of an already-imported PDF.
- **Window**: the supplier's documents over the last 180 days in the records
  and `list_invoices`; the window is stated.
- **Never resolved silently**: both documents shown with their sources, the
  earlier (or already received) one proposed to keep, then wait.
- Hospodskej warns on upload and blocks receiving a second copy with the same
  supplier and number, but cannot when either was unread.

## 2. Price change against the last price paid

- Compare `price_per_base_unit_net` with the **last price actually paid** for
  the same item: the latest received invoice (never a draft or rejected one),
  within 120 days. An older baseline is shown with its date as *jiné cenové
  období*.
- Print per line: old and new price per base unit, the change in Kč and %, and
  the change on this invoice (change × base quantity). Decreases too. Sort by
  Kč on the invoice.
- **Worth attention** above the venue's threshold from setup; with none, above
  Hospodskej's own (more than 8 % and more than 300 Kč on the invoice),
  labelled as Hospodskej's.
- No conversion, no price check: *"cena za jednotku neznámá, jednotka nesedí"*.
- A drop of a third or more is checked for a pack change before it is called a
  saving. A baseline from another supplier is labelled *jiný dodavatel*.

*"Hovězí zadní: 259,00 → 289,00 Kč/kg bez DPH (+30,00 Kč, +11,6 %), na této
faktuře +372,00 Kč. Minulý nákup 4. 12. 2026, FV-2026-1102."*

## 3. Quantity against order and delivery note

- Three columns per item, in base units where conversions exist: **ordered**
  (the `reorder` snapshot as the manager sent it, or the order e-mail),
  **delivered** (the signed dodací list), **invoiced**.
- Outcomes: *shoda*, *chybí X* (delivered less than ordered), *navíc*,
  *fakturováno, ale nedodáno* (invoiced more than delivered: a credit-note
  request draft), *náhrada* (a different code or brand).
- No order and no delivery note: `cannot_check`.

## 4. VAT basis and arithmetic

- **Basis first**: net or gross? Read the column header ("cena bez DPH",
  "Kč/MJ s DPH"). Hospodskej stores unit prices net.
- Per line: quantity × unit price = line total, within the supplier's own
  rounding (0,01 Kč per line unless the invoice shows other decimals).
- Goods and non-goods lines sum to the VAT base per rate; VAT per rate = base ×
  the rate **as printed**; net + VAT + rounding = gross.
- The **zaokrouhlení line is its own line**, never folded into goods and never
  read as a price change.
- A rate missing on a line: `vat_rate_missing`, never filled from memory
  (`../../../shared/secrets-and-rates.md`).
- A gap is a line of its own with its size:

*"Součet řádků 6 432,60 Kč, základ na faktuře 6 462,60 Kč: rozdíl 30,00 Kč,
který žádný řádek nevysvětluje. Chybí řádek, nebo je některý špatně
přečtený?"*

## 5. Credit note linked to the original

- Recognised by its title (dobropis, opravný daňový doklad), negative totals,
  or a printed reference to an original.
- Linked by the printed original number; `original_document_ref.found` says
  whether that original is in the records.
- Name the kind: **return of goods** (quantity leaves stock: a person records
  a vratka or výdejka), **price correction** (no quantity change, cost goes
  down), **deposit return** (a non-goods credit).
- Never netted into another invoice. In Hospodskej a credit note is simply an
  invoice with negative totals and no link field, so the hand-over says to
  note the original number on it.

## 6. Deposits kept out of goods cost

- Lines for záloha, vratný obal, přepravka, paleta, an empty sud or CO2
  cylinder as packaging go to `non_goods_lines` as `deposit`; returned
  packaging as `deposit_return`.
- A balance per packaging type per supplier only when earlier records exist;
  otherwise *zůstatek neznámý*.
- Freight and delivery fees are their own kind, allocated into goods cost only
  when the setup says so.

## 7. Delivery temperature and quality

- Read remarks on the delivery note, the invoice and the e-mail: a temperature,
  "poškozeno", "vráceno řidiči", "reklamace", "chybí".
- Chilled or frozen goods with no recorded temperature: `flag`, *"teplota při
  příjmu nezaznamenána"*. Hospodskej keeps no temperature log; the venue's own
  sheet or probe reading is the evidence.
- The limit comes from the venue's HACCP plan or SOP, never from memory. Out of
  limit: a safety line first, and a pointer to `incident-writeup`.
- Goods refused at the door must not be invoiced, or need a credit note.

## 8. A date in the future

- Issue date, DUZP or delivery date after today (Prague time): `flag` as an
  entry or clock problem, not data. A due date before the issue date: `flag`.

## 9. Supplier not in the list

- IČO not in the setup list or `list_suppliers` (name key as fallback):
  `flag`, and the hand-over to add it (in Hospodskej, the supplier card with
  e-mail, lead time, order days, cut-off).
- A known name with a new IČO, or a known IČO with a new name: `flag` both
  readings; the company may have changed.

## 10. Double receipt

- Goods on this invoice that an approved stock count already included after
  the delivery (a later day, or the same day after the invoice arrived) would
  be added twice. Hospodskej refuses to receive such lines until someone says
  "receive anyway" or "only account for it".
- Goods staff already received by hand on the kiosk: the hand-over is
  „Schválit bez naskladnění“, never a second receipt.
- No stock counts available: `cannot_check`, and the hand-over asks.
