---
name: daily-closing
description: "Reconciles a venue's daily closing (uzávěrka): the drawer count against expected cash rebuilt term by term (POS, card terminal, QR and meal vouchers, opening base, cash operations, tips, write-off deduction), and breaks every cash difference into concrete items that sum to it to the haléř. A difference is never called unexplained while it can be decomposed: what is left is shown as a remainder (zbytek) with its size, and \"rozdíl 0 Kč\" is said only when a closing exists and truly balances, never for a missing one. The closer's explanation and the manager's note are context, never errors; no employee is named as a cause, and patterns go to the manager to review in person. It is read-only: corrections are handed over as what to change in the Hospodskej app, and nothing it proposes can stop a closing from being filed. Use when someone says \"udělej uzávěrku\", \"proč nesedí kasa\", \"rozepiš rozdíl\", \"chybí nám v kase\", \"why is the till short\" or \"reconcile last night's cash-up\"."
compatibility: "Requires none. With the Hospodskej connector it reads investigate_closing, analyze_closing, get_closing, list_closings, list_cash_operations, get_open_period_payments, list_cancelled_pos_bills, get_pos_voids_summary and compare_closings. Without it, it works from the POS closing print or export, the card terminal settlement and the drawer count the user gives, and says which of the three is missing and what that leaves unchecked."
---

# Daily Closing

A closing (uzávěrka) checks the money a venue took against what the till says
it took. This skill rebuilds expected cash the way Hospodskej computes it and
breaks the difference into items with evidence. What cannot be matched is a
remainder with its size, never "nevysvětleno".

**Quick start**

```
→ The day's closing(s) and window, or "uzávěrka chybí"; freshness
→ Expected cash rebuilt in code; difference = items + "zbytek"
→ Notes as context, corrections handed over, record saved
```

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup": payment methods taken, tips paid from the drawer or not, delivery or
owner's tables, business-day boundary, configured opening float.

| Input | Source |
|---|---|
| Stored and earlier closings, windows | `list_closings`, `get_closing`, `compare_closings` |
| Equation, findings, difference items | `investigate_closing`; `analyze_closing` with `terminal_total` when the user has the slip |
| Cash operations | `list_cash_operations`, all statuses, the window's dates |
| Voids, discounts, cancelled bills | `get_pos_voids_summary`, `list_cancelled_pos_bills` |
| POS closing print or export, card terminal settlement, drawer count (ideally per denomination), payout receipts | The user: photo, PDF, CSV / XLSX |
| Venue dataset | `data-consolidate`, if it ran (`../../shared/contracts/venue-dataset.md`) |

## Workflow

### Step 1 — Find the closing and its window

**Read the closing's own window, never the calendar day.** Each closing covers
everything since the previous one: a day can hold two, and one can cover three
days. `list_closings` with `business_date` returns those filed that day.
Without the connector, take the window from the POS print header.

**A missing closing is "uzávěrka chybí", never "rozdíl 0 Kč"**
(`../../shared/absent-is-not-zero.md`). Say whether the uncovered trading days
are a gap (a later closing skipped them) or the open tail since the last
closing, which is normal for a venue that closes every few days and worth a
reminder only once it grows:
*"Za sobotu 19. 12. uzávěrka chybí (tržba 41 280 Kč s DPH). U vás se uzavírá
jednou za dva dny, takže je to zatím otevřené období, ne mezera."*

**This skill never files a closing**; staff do, on the kiosk or in the POS.
Asked for one with nothing filed, it computes a preview from
`get_open_period_payments` (or the POS export) and the user's drawer count,
labelled *"náhled, neodevzdáno"*.

### Step 2 — Gather the sources and state freshness

**Start with `investigate_closing`, then verify it**: each of its
`difference_items` is checked against `get_closing` and `list_cash_operations`
before it is stated. **Ask for the terminal slip total** and pass it to
`analyze_closing`: the slip is the only independent check of card money. Which
source wins is in `reference/closing-sources.md`.
*"Uzávěrka pá 18. 12. 16:02 až 23:47. Pokladna do 23:47, pohyby hotovosti do
23:40, terminálový lístek nemám, karty proto ověřené jen proti pokladně."*

### Step 3 — Rebuild expected cash in code

**Every term is computed, printed in the figures block and compared with what
was stored** (`../../shared/computed-figures.md`), using the equation in
`../../shared/gastro-domain.md` "The closing". Payouts count when pending or
approved, never rejected; tips paid from the drawer, fictitious-table cash,
own-drawer products and the mirror difference enter only under the venue's
settings. Difference = counted − expected; negative means the till is short.

- A method the venue has not configured is "nenastaveno", never 0.
- **No payment split entered at all means expected cash is unknowable**
  (Hospodskej stores it empty): *"Očekávanou hotovost nejde spočítat, v
  uzávěrce chybí karta i ostatní platby. Rozdíl proto neuvádím."*
- The opening base says where it came from: previous closing's count, morning
  count, configured float, or none.
- Stored expected cash off the recomputation by more than 2 haléře is a manual
  correction or an older formula; name which, with its reason.

### Step 4 — Decompose the difference

**Every koruna lands in an item or in the remainder, and the parts sum to the
difference to the haléř, in code.** The order is fixed:

1. Hospodskej's own items, in its order: each rejected cash operation, the
   mirror difference not put into the drawer, a missing opening base.
2. Evidence-backed items from `reference/difference-items.md`, in the order
   given there. **An item needs a record that shows it.**
3. **A candidate that fits by size but has no record is not subtracted.** It
   stands beside the remainder with its cheapest check.

The remainder is labelled as that file says.

### Step 5 — Read the context: closer's explanation, manager's note

**Both are context, not errors.** The closer answers from a closed set (same
file); "neví" is a legitimate answer. The explanation decides which check runs
first; it is never proof and never a fault, and "poznámka nesedí" is never
written. When the data points elsewhere, say so and let the note stand:
*"Zavírající uvedl(a) „spropitné z kasy“. Data ukazují dvojí odečet QR 380 Kč;
spropitné to nevylučuje."*

### Step 6 — Look across closings

**Patterns are reported by shift or window, never by person**, and theft is
never stated as a cause. Compare with the previous closing (`compare_closings`)
and scan the last 30 days for a remainder that repeats in one direction, on one
weekday or one kind of shift: *"Zbytek „chybí v kase“ se za 30 dní opakuje u 4
z 9 uzávěrek, vždy po nedělní směně. Doporučuji, aby to manažer prošel
osobně."* Then stop.

### Step 7 — Hand over corrections, never make them

**Read-only, and nothing proposed may block the closer.** Each correction says
what to change, where in the Hospodskej app (the screen's Czech name), and what
it does to the difference: base or counted cash, by the manager on the
closing's detail, with a reason; a Foodora table marked as fictitious cash under
"Sledované stoly"; a missing method switched on under "Platební metody".
Rejection of a cash operation is final; a legitimate one is explained in the
approval note that a mismatched closing needs anyway.

A blocking fix is replaced by its non-blocking version: *"Povinná fotka
terminálu před odevzdáním by zavírajícího zablokovala. Navrhuji připomínku na
kiosku a ranní report, kde lístek chybí."*

## Approval gates

Per `../../shared/approval-gates.md`. Saving a venue fact into setup (*"náš
terminál obsahuje i Qerko"*) needs a yes after the user saw it. A message to
staff about a difference is drafted only on request, names no cause and no
person; the manager sends it.

## Output

The reply, per `../../shared/replies.md`: a headline line, the breakdown table
(Položka | Částka | Doklad, at most 12 rows), the remainder and its check, then
*"Co změnit v aplikaci Hospodskej"*. The page
`report-output/uzaverka-<venue_id>-<YYYY-MM-DD>.html` follows
`../../shared/artifact-style.md`, with an equation table and a breakdown bar.
The `closing-record` goes to
`report-output/records/closing-<venue_id>-<YYYY-MM-DD>.json`. A drafted staff
message sits in `=== ZPRÁVA PRO TÝM — K ODESLÁNÍ ===`.

## Edge cases and failure modes

- **Two closings in one day.** Each is decomposed on its own window; the day
  line sums them and says so.
- **One closing over three days.** The difference belongs to the window.
- **Closer edited the POS figures** ("upraveno uživatelem"): context; show the
  edited and the POS value side by side.
- **A large surplus** is decomposed before it is called tips: an unrecorded
  deposit or a cash bill keyed as card looks the same.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | POS print/export + terminal settlement + drawer count; rejected operations, mirror and base only when the user's records show them |
| Terminal slip | Card checked against the POS only; "terminál neověřen" on the freshness line |
| Drawer count | Expected cash only; "napočtená hotovost chybí" |
| POS export | Revenue rests on the print's claim |
| Cash operations list | Payouts as stored on the closing; rejected ones unverifiable, said so |

## Chain position

Chain 3, `morning-venue-pulse`, runs this in **check mode**: Steps 1 to 4 only,
no questions, no terminal slip, no corrections. Either mode hands a
`closing-record` (`mode: check` or `full`) to `morning-report`.

## Reference files

- `reference/difference-items.md`: Step 4, always, before any item is named.
- `reference/closing-sources.md`: Step 2, when two sources are read or one is
  missing.
- `../../shared/contracts/closing-record.md`: when saving the record.
