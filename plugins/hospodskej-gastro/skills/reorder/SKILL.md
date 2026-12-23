---
name: reorder
description: "Drafts one order per supplier from current stock, pars and minimums, the sales forecast, booked events, expiring batches and Hospodskej's own order suggestions, timed to each supplier's order days, cut-off and lead time. Quantities are computed in code over the window until the next delivery, rounded up only to pack sizes the supplier stated, and never padded by inflating the forecast. An item with no par gets no quantity (\"bez minima, nenavrhuji\"), and a draft that cannot go out is marked DRŽENO with the reason: no contact, cut-off passed, price or pack unknown. A person sends every order; afterwards each sent order is checked against the invoice or delivery note, and a missing delivery is \"nedoručeno\", never assumed delivered. Use when someone says \"co mám objednat\", \"připrav objednávky\", \"objednávka na pátek\", \"dojde nám pivo?\", \"co objednat k Makru\", \"přišlo všechno?\", \"what should I order\", \"draft the orders\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_stock_items, list_low_stock, list_order_suggestions, get_sales_forecast, list_events, list_expiring_stock, list_suppliers, list_recipes, get_recipe and list_invoices / get_invoice for the delivery check; orders still leave from the manager's own mailbox or the Hospodskej app. Without it, it works from a stock count or export, pars from the setup or the sheet, the supplier list in setup and saved invoice records; with no forecast it uses usage history and says so."
---

# Reorder

The skill does the ordering arithmetic per supplier and delivery and stops at a
draft. Hospodskej's own nightly suggestions are shown and reconciled, never
silently replaced.

**Quick start**

→ Find the venue setup: suppliers, their calendars and packs, pars
→ Work out each supplier's next delivery and the window it has to cover
→ Stock position, demand over the window, quantities in code
→ One draft per supplier, or DRŽENO with the reason; a person sends
→ After delivery: check each sent order against the invoice or delivery note

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): suppliers with contact, order days, cut-off, lead time, delivery
days, minimum order value and pack sizes; pars per item; opening hours and
closed days; the delivery address.

| Input | Source |
|---|---|
| Stock on hand, par (minimum) and maximum | `list_stock_items`, `get_stock_item`, `list_low_stock` (`out_of_stock`, `depleting_fast`, `below_par`); a count sheet or export |
| Open suggestions, expiring batches | `list_order_suggestions`, `list_expiring_stock` |
| Demand | `get_sales_forecast` (covers, range); `list_events` or `event-quote` output (confirmed headcount and menu); `list_recipes`, `get_recipe` |
| Suppliers | `list_suppliers` (contact, lead time), setup (order days, cut-off) |
| Pack sizes and last prices | Invoice records (`../../shared/contracts/invoice-record.md`), supplier price list |
| Earlier orders | Saved order snapshots `objednavky/` |

## Workflow

### Step 1 — Each supplier's calendar

**Every order is timed to its supplier's own order days, cut-off and lead
time, in Prague time.** The next delivery is the earliest order day whose
cut-off is still ahead, plus the lead time; the window runs from that delivery
to the following one. With no order days or cut-off on record, the draft is
made and its timing marked *neznámé*, never assumed "tomorrow".

*"Makro: objednávka dnes do 14:00, dodání zítra 19. 12., pokrývá do další
dodávky v úterý 22. 12. (2 provozní dny, pondělí zavřeno)."*

### Step 2 — Stock position

**Count what is on hand now and what is already on order, and nothing
invented** (`../../shared/absent-is-not-zero.md`). Only orders the manager
confirmed as sent and not yet delivered are on order. State the last inventura
and how many days of book movements sit on top of it. **Negative book stock is a
data finding**, usually a missing příjemka or a recipe deducting too much: the
quantity is computed from zero and the line says so.

### Step 3 — Demand over the window

**Demand is the forecast as given, booked events as booked, and usage as
recorded; never a padded number.** The methods are in
`reference/par-and-forecast.md`.

*"Sobota 26. 12.: předpověď 142 hostů (rozptyl 118-160), plus svatba 80 osob s
potvrzeným menu. Počítám 142 + 80, ne horní mez."*

### Step 4 — Quantities, in code

**Need = demand over the window + par − usable stock − on order, rounded up to
the pack the supplier stated.** The par is the only buffer. All of it runs in
code with a figures block (`../../shared/computed-figures.md`).

- **No par, no quantity**: *"bez minima, nenavrhuji"*, listed separately with
  a suggestion to set one. An open Hospodskej suggestion for it is shown as
  Hospodskej's.
- **No stated pack**: the quantity stays in the base unit and the line says
  *"balení u dodavatele neuvedeno"*. Never a guessed carton.
- **Hospodskej suggested a different quantity**: show both with their reasons;
  the manager picks.
- **A manager's own adjustment** (*"dej o 20 % víc"*) is applied and labelled on
  the lines they named, never folded into the forecast.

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
contact person from setup. **No prices, no other supplier's name, no food cost,
no internal notes**: re-read each draft alone and reject it if it holds any.

### Step 6 — Hand over; a person sends

**The order leaves from the manager's own mailbox or phone, never from
Claude**: the manager copies the block, or the Hospodskej app composes the
e-mail and „Objednáno“ there records what was sent. A send is recorded only when
the manager says it went, with their date and channel.

### Step 7 — Did it arrive

**A delivery is confirmed by a document, never by the order.** Once the
expected delivery date has passed (Hospodskej waits lead time plus two days),
compare each sent order with invoice records and delivery notes, line by line:
*doručeno*, *doručeno částečně (chybí: …)*, *náhrada*, or *nedoručeno* when no
document is found, with the search stated. It may only be unscanned, so ask:

*"Objednávka Pivovar Hradní z 14. 12.: k 18. 12. nenalezena faktura ani
dodací list (list_invoices 14.-18. 12.). Vedu jako nedoručeno. Přišly sudy a
jen doklad není nahraný?"*

Missing lines roll into the next order only when the manager says so.

## Approval gates

Per `../../shared/approval-gates.md`: **a person sends every order**, and the
reply never says "objednáno" or "odesláno" about one the manager has not
confirmed. A par, pack size or supplier calendar is saved to setup only after
the manager saw the exact value and said yes; in Hospodskej they change it on
the item or supplier card. A missing order is a reminder for the manager, never
a gate on the kiosk.

## Output

Per `../../shared/replies.md`: the freshness line, one line per supplier
(*"Makro: 9 položek, do 14:00"*, *"Pivovar Hradní: DRŽENO, chybí e-mail"*), then
every draft in full, then `=== INTERNÍ PŘEHLED — NEPOSÍLAT ===` (expected cost
from the last invoices, need calculation, items with no par) and the figures
block.

```
=== OBJEDNÁVKA — K ODESLÁNÍ — Makro Cash & Carry ===
Bistro U Lípy, Lipová 12, Praha. Dodání: so 19. 12. do 10:00.
- Rajčata: 2 bedny po 5 kg
Kontakt: Tomáš Beneš, telefon dle nastavení.
=== KONEC ===
```

A held draft has DRŽENO in place of K ODESLÁNÍ and its reason on the first
line. Saved per supplier:
`objednavky/objednavka-<dodavatel>-<YYYY-MM-DD>.xlsx` (lines, quantities,
packs, status `koncept` / `odesláno <datum>`).

## Edge cases and failure modes

- **Draught beer**: kegs are ordered whole; the measured keg yield comes from
  setup, never an invented one.
- **Christmas closures**: closed days come from setup or the supplier; a window
  is never stretched or shortened by assumption.
- **An item two suppliers carry**: ordered from the item's supplier; the other
  is mentioned, not split.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Stock and pars from the latest count sheet or export, labelled with its date, or the setup |
| Forecast | Usage history, labelled *bez předpovědi* |
| Recipes | Events listed, not added |
| Invoice records or documents | Step 7 is *nepotvrzeno* for every order, never "doručeno" |

## Chain position

Not in a numbered chain. When a new supplier was chosen in `supplier-sourcing`,
its pack sizes and order days count once the manager entered them.

## Reference files

| File | Load when |
|---|---|
| `reference/par-and-forecast.md` | Steps 3 and 4, always |
| `../../shared/contracts/invoice-record.md` | Steps 4 and 7 |
