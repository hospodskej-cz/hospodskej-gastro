# Invoice checks

Step 6 of `invoice-intake`. Each check is **run in code over the extracted
record** and ends `ok`, `flag`, `cannot_check` (with the reason) or
`not_applicable`. A check that did not run is never `ok`.

## 1. Duplicate

- **Hard match**: same supplier IČO (or supplier key when no IČO was read),
  same normalised invoice number, same document type.
- **Soft match**: same supplier, gross total and issue date, different number.
- **Window**: the supplier's documents over the last 180 days in the records
  and `list_invoices`; the window is stated.
- **Never resolved silently**: show both with sources, propose to keep the
  earlier (or already received) one, wait.
- Hospodskej refuses a second copy, but not when the number or supplier was
  unread; then only the soft match can catch it.

## 2. Price change against the last price paid

- Compare `price_per_base_unit_net` with the **last price actually paid** for
  the same item: the latest received invoice (never a draft or rejected one),
  within 120 days. An older baseline is shown with its date as *jiné cenové
  období*; one from another supplier as *jiný dodavatel*.
- Print per line, decreases too, sorted by Kč on the invoice: old and new price,
  the change in Kč and %, and the change × base quantity.
- **Worth attention** above the venue's `price_change_threshold`; with none,
  above Hospodskej's own (more than 8 % and more than 300 Kč on the invoice),
  labelled as Hospodskej's, which never receives such an invoice by itself.
- No conversion, no price check: *"cena za jednotku neznámá, jednotka nesedí"*.
- A drop of a third or more is checked for a pack change (1 kg became 500 g)
  before it is called a saving.

*"Hovězí zadní: 259,00 → 289,00 Kč/kg bez DPH (+30,00 Kč, +11,6 %), na této
faktuře +372,00 Kč. Minulý nákup 4. 12. 2026, FV-2026-1102."*

## 3. Quantity against order and delivery note

- Per item, in base units where possible: **ordered** (the sent `reorder`
  snapshot or order e-mail), **delivered** (the signed dodací list),
  **invoiced**.
- Outcomes: *shoda*, *chybí X* (delivered less than ordered), *navíc*,
  *fakturováno, ale nedodáno* (invoiced more than delivered: a credit-note
  request draft), *náhrada* (a different code or brand).
- No order and no delivery note: `cannot_check`.

## 4. VAT basis and arithmetic

- **Basis first**: net or gross, from the column header ("cena bez DPH",
  "Kč/MJ s DPH"). Hospodskej stores unit prices net.
- Per line: quantity × unit price = line total, within the supplier's own
  rounding (0,01 Kč per line unless the invoice shows other decimals).
- Goods and non-goods lines sum to the VAT base per rate; VAT per rate = base ×
  the rate **as printed**; net + VAT + rounding = gross.
- The **zaokrouhlení line is its own line**, never folded into goods or read as
  a price change. A missing rate is `vat_rate_missing`, never filled from memory.
- A gap is a line of its own with its size:

*"Součet řádků 6 432,60 Kč, základ na faktuře 6 462,60 Kč: rozdíl 30,00 Kč,
který žádný řádek nevysvětluje. Chybí řádek, nebo je některý špatně
přečtený?"*

## 5. Credit note linked to the original

- Recognised by its title, negative totals or a reference to an original;
  linked by the printed original number, `found: false` when it is not in the
  records.
- Name the kind: **return of goods** (quantity leaves stock: a person records
  a vratka or výdejka), **price correction** (no quantity change, cost goes
  down), **deposit return** (a non-goods credit).
- Never netted into another invoice. The hand-over says to note the original
  number on it in Hospodskej, which has no link field.

## 6. Deposits kept out of goods cost

- Lines for záloha, vratný obal, přepravka, paleta, an empty sud or CO2
  cylinder as packaging are `deposit`; returned packaging is `deposit_return`.
- A balance per packaging type per supplier only when earlier records exist;
  otherwise *zůstatek neznámý*.
- Freight and delivery fees are allocated into goods cost only when the setup
  says so.

## 7. Delivery temperature and quality

- Read remarks on every document: a temperature, "poškozeno", "vráceno řidiči",
  "reklamace", "chybí".
- Chilled or frozen goods with no recorded temperature: `flag`, *"teplota při
  příjmu nezaznamenána"*. The evidence is the venue's own sheet or probe reading.
- The limit comes from the venue's HACCP plan or SOP, never from memory. Out of
  limit: a safety line first, and a pointer to `incident-writeup`.
- Goods refused at the door must not be invoiced, or need a credit note.

## 8. A date in the future

- Issue date, DUZP or delivery date after today (Prague time), or a due date
  before the issue date: `flag` as an entry or clock problem, not data.

## 9. Supplier not in the list

- IČO not in the setup list or `list_suppliers` (name key as fallback):
  `flag`, and the hand-over to add the supplier.
- A known name with a new IČO, or a known IČO with a new name: `flag` both
  readings.

## 10. Double receipt

- Goods an approved stock count already included after the delivery (a later
  day, or the same day after the invoice arrived) would be added twice.
  Hospodskej refuses such lines until someone says "receive anyway" or "only
  account for it": hand over that question, do not answer it.
- Goods staff already received by hand on the kiosk: the hand-over is
  „Schválit bez naskladnění“, never a second receipt.
- No stock counts available: `cannot_check`, and the hand-over asks whether the
  goods were already counted.
