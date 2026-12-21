---
name: reorder
description: "Drafts one order per supplier from current stock, pars and minimums, the sales forecast, booked events, expiring batches and Hospodskej's own order suggestions, timed to each supplier's order days, cut-off and lead time. Quantities are computed in code over the window until the next delivery, rounded up only to pack sizes the supplier stated, and never padded by inflating the forecast. An item with no par gets no quantity (\"bez minima, nenavrhuji\"), and a draft that cannot go out is marked DRŽENO with the reason: no contact, cut-off passed, price or pack unknown. A person sends every order; afterwards each sent order is checked against the invoice or delivery note, and a missing delivery is \"nedoručeno\", never assumed delivered. Use when someone says \"co mám objednat\", \"připrav objednávky\", \"objednávka na pátek\", \"dojde nám pivo?\", \"co objednat k Makru\", \"přišlo všechno?\", \"what should I order\", \"draft the orders\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_stock_items, list_low_stock, list_order_suggestions, get_sales_forecast, list_events, list_expiring_stock, list_suppliers, list_recipes, get_recipe and list_invoices / get_invoice for the delivery check; orders still leave from the manager's own mailbox or the Hospodskej app. Without it, it works from a stock count or export, pars from the setup or the sheet, the supplier list in setup and saved invoice records; with no forecast it uses usage history and says so."
---

# Reorder

Ordering is where a venue either 86's the svíčková at 19:00 on Saturday or
bins four kilos of salmon on Tuesday. Both come from the same habit: ordering
by feel, from the doorway of the cold room, ten minutes before the cut-off.

The failures repeat. Nobody looked at the Friday wedding for 80 when the meat
order went out. Cream is ordered while six litres expiring tomorrow sit behind
the door. The brewery order goes in after its cut-off and everyone assumes the
kegs will come. Every line is padded "for safety" and waste goes up. And
yesterday's delivery is assumed complete because it was ordered.

This skill does the arithmetic per supplier and per delivery, and stops at a
draft. Hospodskej already runs a nightly scan that turns forecast covers into
order suggestions; when its suggestions exist they are shown and reconciled,
never silently replaced.

**Quick start**

→ Find the venue setup: suppliers, order days, cut-offs, lead times, pack sizes, pars
→ Work out each supplier's next delivery and the window it has to cover
→ Read the stock position: on hand, pars, low stock, expiring batches, open orders
→ Demand over the window: forecast as given, booked events, usage history
→ Quantities in code: need, rounded up to the supplier's stated pack
→ One draft per supplier, or DRŽENO with the reason
→ Hand over; a person sends; record the send only when they say so
→ After delivery: check each sent order against the invoice or delivery note

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): suppliers with contact, order days, cut-off, lead time, delivery
days, minimum order value and pack sizes; pars per item; opening hours and
closed days; the delivery address.

| Input | Source | Form |
|---|---|---|
| Stock on hand, base unit, par (minimum) and maximum | `list_stock_items`, `get_stock_item`; a count sheet or export | Connector or file |
| What runs short and why | `list_low_stock` (`out_of_stock`, `depleting_fast`, `below_par`, days to stock-out, lead time) | Connector |
| Hospodskej's open suggestions | `list_order_suggestions` (proposed quantity, supplier) | Connector |
| Forecast per day | `get_sales_forecast` (revenue, covers, range) | Connector; else usage history |
| Booked events | `list_events`, the event's confirmed headcount and menu | Connector or `event-quote` output |
| Expiring batches | `list_expiring_stock` | Connector |
| Recipes for exploding demand | `list_recipes`, `get_recipe` | Connector or recipe files |
| Suppliers | `list_suppliers` (contact, lead time), setup (order days, cut-off) | Connector and setup |
| Pack sizes and last prices | Invoice records (`../../shared/contracts/invoice-record.md`), supplier price list | Records |
| Earlier orders | Saved order snapshots `objednavky/` | Records |

## Workflow

### Step 1 — Each supplier's calendar

**Every order is timed to its supplier's own order days, cut-off and lead
time, in Prague time.** The next delivery is the earliest order day whose
cut-off is still ahead, plus the lead time; the window runs from that delivery
to the following one. A bakery delivering daily has a one-day window; a wine
merchant delivering on Thursdays has a seven-day one.

`list_suppliers` shows contact and lead time. If its answer does not show
order days and cut-off, take them from setup (Hospodskej keeps them on the
supplier card); if neither has them, the draft is made and its timing marked
*neznámé*.

*"Makro: objednávka dnes do 14:00, dodání zítra 21. 12., pokrývá do další
dodávky v úterý 23. 12. (2 provozní dny, pondělí zavřeno)."*

### Step 2 — Stock position

**Usable stock is what is on hand now, plus what is already on order, and
nothing invented.** Read on hand, par and maximum per item, Hospodskej's
low-stock reasons, expiring batches, and open orders: earlier snapshots the
manager confirmed as sent and not yet delivered. A drafted order nobody
confirmed sending is not on order.

State the freshness: the last inventura and how many days of book movements
sit on top of it. **Negative book stock is a data finding**, usually a missing
příjemka or a recipe deducting too much: the quantity is computed from zero
and the line says so. **Expiring stock is used first**, flagged by name and
date, and never raises an order unless the manager says it will be written
off.

### Step 3 — Demand over the window

**Demand is the forecast as given, booked events as booked, and usage as
recorded; never a padded number.** The methods are in
`reference/par-and-forecast.md`: forecast covers exploded through recipes when
recipes and a sales mix exist (Hospodskej's nightly method), else average daily
usage over the open days in the window. Events add their confirmed headcount
through their menu; an event with an unconfirmed headcount is listed, not
added. The forecast's point value is used and its range shown, never its top.
Weather and holidays from `get_sales_forecast` are context, not a multiplier.

*"Pátek 26. 12.: předpověď 142 hostů (rozptyl 118-160), plus svatba 80 osob s
potvrzeným menu. Počítám 142 + 80, ne horní mez."*

### Step 4 — Quantities, in code

**Need = demand over the window + par − usable stock − on order, rounded up to
the pack the supplier stated.** The par is the only buffer and it is explicit;
there is no hidden safety factor. All of it runs in code with a figures block
(`../../shared/computed-figures.md`).

- **No par, no quantity**: *"bez minima, nenavrhuji"*, listed separately with
  a suggestion to set one. If Hospodskej already has an open suggestion for
  it, that suggestion is shown as Hospodskej's.
- **No stated pack**: the quantity stays in the base unit and the line says
  *"balení u dodavatele neuvedeno"*. Never a guessed carton.
- **Above the maximum** or the storage the setup states: capped and flagged.
- **Hospodskej suggested a different quantity**: both are shown with their
  reasons; the manager picks.
- **A manager's own adjustment** (*"dej o 20 % víc, bude hezky"*) is applied as
  a labelled manager adjustment on the lines they named, never folded into the
  forecast.

### Step 5 — One draft per supplier, or DRŽENO

**Each supplier gets one draft, ready to send, or the same draft marked DRŽENO
with the reason.** Held when:

- **No contact**: no e-mail or phone in setup or `list_suppliers`.
- **Cut-off passed**: *"uzávěrka dnes ve 14:00 proběhla; nejbližší termín
  čtvrtek do 14:00, dodání pátek"*.
- **Price unknown** for a line: no price paid on record and no price list. The
  manager decides whether to order blind.
- **Pack unknown** for a line, when the supplier only sells in packs.
- **Below the supplier's minimum order value**: the gap is stated and merging
  with the next order offered; never topped up with items nobody needs.

The draft carries the venue, the delivery address and requested delivery date,
the lines as the supplier knows them (their code and name, number of packs),
empty kegs or crates to collect only when the manager gave the count, and the
contact person from setup. **No prices, no other supplier's name, no internal
figures**; the expected cost sits in a separate internal block.

### Step 6 — Hand over; a person sends

**The order leaves from the manager's own mailbox or phone, never from
Claude.** With Hospodskej, the app composes the order as an e-mail from the
manager's own address and „Objednáno“ records what was sent and marks the
suggestions ordered. Without it, the manager copies the block. The send is
recorded only when the manager says it went, with their date and channel
(e-mail, phone, the supplier's portal); until then it is not on order.

### Step 7 — Did it arrive

**A delivery is confirmed by a document, never by the order.** Once the
expected delivery date has passed (Hospodskej waits lead time plus two days),
each sent order is compared with invoice records and delivery notes, line by
line: *doručeno*, *doručeno částečně (chybí: …)*, *náhrada*, or
*nedoručeno* when no invoice or delivery note is found, with the search
stated. "Nedoručeno" may also mean "delivered, document not scanned yet", so
the reply asks instead of deciding.

*"Objednávka Pivovar Hradní z 16. 12.: k 20. 12. nenalezena faktura ani
dodací list (list_invoices 16.-20. 12.). Vedu jako nedoručeno. Přišly sudy a
jen doklad není nahraný?"*

Missing lines roll into the next order only when the manager says so.

## Approval gates

Per `../../shared/approval-gates.md`: **a person sends every order**; no send
tool is called, even when one exists, and the reply never says "objednáno" or
"odesláno" about an order the manager has not confirmed. A yes covers the
drafts shown, to the suppliers shown. A par, pack size or supplier calendar is
saved to setup only after the manager saw the exact value and said yes; in
Hospodskej they change it on the item or supplier card. Nothing here blocks
staff: a missing order is a reminder for the manager, never a gate on the
kiosk.

## Output

Per `../../shared/replies.md`: the freshness line, one line per supplier
(*"Makro: 9 položek, do 14:00"*, *"Pivovar Hradní: DRŽENO, chybí e-mail"*), then
every draft in full, then the internal block and the figures block.

```
=== OBJEDNÁVKA — K ODESLÁNÍ — Makro Cash & Carry ===
Bistro U Lípy, Lipová 12, Praha. Dodání: so 21. 12. do 10:00.
- Rajčata: 2 bedny po 5 kg
- Mléko plnotučné 1 l: 2 kartony po 6 ks
Kontakt: Tomáš Beneš, telefon dle nastavení.
=== KONEC ===

=== INTERNÍ PŘEHLED — NEPOSÍLAT ===
Očekávaná cena z posledních faktur, výpočet potřeby, položky bez minima.
=== KONEC ===
```

A held draft has the same shape with DRŽENO in place of K ODESLÁNÍ and its
reason on the first line. Each draft is re-read alone and rejected if it holds
a price, another supplier, food cost or an internal note. Saved: the order
snapshot per supplier as `objednavky/objednavka-<dodavatel>-<YYYY-MM-DD>.xlsx`
(lines, quantities, packs, status `koncept` / `odesláno <datum>` as the
manager stated), which Step 7 reads back.

## Edge cases and failure modes

- **A wedding with a confirmed menu**: added through the recipes; the extra
  quantity is shown as its own line so it can be dropped if the event moves.
- **An event with "asi 60 lidí"**: listed, not added, with what it would add.
- **Draught beer**: kegs are ordered whole; the venue's measured keg yield from
  setup, never an invented one; empties returned only as counted.
- **Christmas closures**: supplier and venue closed days come from setup or the
  supplier; a window is never stretched or shortened by assumption.
- **An item two suppliers carry**: ordered from the item's supplier; the other
  is mentioned, not split.
- **Forecast missing for some days**: those days use usage history, labelled.
- **Inventura ten days old**: book stock is used, the age is on the first line.
- **A Hospodskej suggestion for an item without par**: shown as Hospodskej's,
  with the suggestion to set a par.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Stock from the latest count sheet or export, labelled with its date; pars from setup or the sheet; no Hospodskej suggestions to reconcile |
| Forecast | Usage history over 14 days, labelled *bez předpovědi*; with no movements either, par only |
| Recipes | No explosion: events listed, not added; usage history for the rest |
| Supplier order days and cut-off | Draft made, timing *neznámé*; never assumed "tomorrow" |
| Pack sizes | Quantities in base units, flagged |
| Invoice records or documents | Step 7 is *nepotvrzeno* for every order, never "doručeno" |
| Code execution | *"Spočítáno čtením, ne výpočtem, ověřte."* Figures block kept |

## Chain position

Not a member of a numbered chain. Reads
`../../shared/contracts/invoice-record.md` for pack sizes, last prices and the
delivery check, and a supplier-bid selection record when a new supplier was
chosen (its pack sizes and order days, once the manager entered them). Its own
order snapshots are read back only by Step 7.

## Reference files

| File | Load when |
|---|---|
| `reference/par-and-forecast.md` | Steps 3 and 4, always, before any quantity |
| `../../shared/contracts/invoice-record.md` | Steps 4 and 7: packs, prices, deliveries |
| `../../shared/absent-is-not-zero.md` | Steps 2 and 7: stale stock, missing deliveries |
| `../../shared/computed-figures.md` | Step 4: the figures block |
| `../../shared/approval-gates.md` | Steps 5 and 6: the send gate |
| `../../shared/replies.md` | Output: outbound and internal blocks |
