---
name: daily-closing
description: "Reconciles a venue's daily closing (uzávěrka): the drawer count against expected cash rebuilt term by term (POS, card terminal, QR and meal vouchers, opening base, cash operations, tips, write-off deduction), and breaks every cash difference into concrete items that sum to it to the haléř. A difference is never called unexplained while it can be decomposed: what is left is shown as a remainder (zbytek) with its size, and \"rozdíl 0 Kč\" is said only when a closing exists and truly balances, never for a missing one. The closer's explanation and the manager's note are context, never errors; no employee is named as a cause, and patterns go to the manager to review in person. It is read-only: corrections are handed over as what to change in the Hospodskej app, and nothing it proposes can stop a closing from being filed. Use when someone says \"udělej uzávěrku\", \"proč nesedí kasa\", \"rozepiš rozdíl\", \"chybí nám v kase\", \"why is the till short\" or \"reconcile last night's cash-up\"."
compatibility: "Requires none. With the Hospodskej connector it reads investigate_closing, analyze_closing, get_closing, list_closings, list_cash_operations, get_open_period_payments, list_cancelled_pos_bills, get_pos_voids_summary and compare_closings. Without it, it works from the POS closing print or export, the card terminal settlement and the drawer count the user gives, and says which of the three is missing and what that leaves unchecked."
---

# Daily Closing

A closing (uzávěrka) checks the money a venue took against what the till says
it took. When it does not match, the usual result is one red number, "−340 Kč",
with no story: the closer goes home worried, the manager suspects the wrong
thing, and three days later nobody remembers that 300 Kč was a tip taken out
of the drawer and 40 Kč was two coins.

This skill makes that number tell its story. It rebuilds expected cash the way
Hospodskej computes it and decomposes the difference into concrete items with
evidence: a rejected výdej the drawer is still expected to hold, an opening
base left out of the count, a Qerko payment deducted twice, Foodora cash the
till booked as cash. What cannot be matched is a remainder with its size, never
"nevysvětleno". It also stops the quieter failures: a missing closing reported
as "rozdíl 0 Kč", a closer's honest note flagged as a problem, a difference
read as a person.

**Quick start**

```
→ Venue setup, then the closing(s) of the business day and their window
→ None filed: "uzávěrka chybí" plus the uncovered trading days; never "rozdíl 0 Kč"
→ Freshness line: POS to when, terminal slip yes/no, cash operations to when
→ Rebuild expected cash term by term in code; compare with the stored figure
→ Decompose: Hospodskej's own items first, then evidence-backed catalogue items
→ Remainder named with its size ("zbytek"), open candidates with their cheapest check
→ Closer's explanation and manager's note quoted as context, never as faults
→ Patterns across closings: by shift or window only, to the manager in person
→ Corrections handed over as what to change in the Hospodskej app; nothing blocks
→ Page + closing-record saved; the reply is the breakdown and what to check
```

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup": payment methods taken, tips paid from the drawer or not, delivery or
owner's tables, business-day boundary, configured opening float. Each changes
the equation.

| Input | Source | Form |
|---|---|---|
| Stored closings, windows, earlier closings | `list_closings`, `get_closing`, `compare_closings` | Connector |
| Equation, findings, difference items | `investigate_closing` (one call); `analyze_closing` with `terminal_total` when the user has the slip | Connector (analysis: a lead, checked before it is stated) |
| Cash operations of the window | `list_cash_operations`, all statuses, the window's dates | Connector |
| Open period, nothing filed yet | `get_open_period_payments` | Connector |
| Voids, discounts, cancelled bills | `get_pos_voids_summary`, `list_cancelled_pos_bills` | Connector |
| POS closing print or export | The user | Photo, PDF, CSV / XLSX |
| Card terminal settlement | The user (slip or acquirer portal export) | Photo, PDF, CSV |
| Drawer count | The user or the closer | Total, ideally per denomination |
| Payouts without Hospodskej | The user (notebook, receipts) | Photo, list |
| Venue dataset | `data-consolidate`, if it ran | `../../shared/contracts/venue-dataset.md` |

## Workflow

### Step 1 — Find the closing and its window

**Read the closing's own window, never the calendar day.** Hospodskej closings
form one chain, each covering everything since the previous one: a day can
hold two closings, and one closing can cover three days. `list_closings` with
`business_date` returns those filed that day, each with its "od ... do ...".
Without the connector, take the window from the POS print header.

**A missing closing is "uzávěrka chybí", never "rozdíl 0 Kč".** Say whether the
uncovered trading days are a gap (a later closing skipped them) or the open
tail since the last closing, which is normal for a venue that closes every few
days and worth a reminder only once it grows:
*"Za sobotu 19. 12. uzávěrka chybí (tržba 41 280 Kč s DPH). U vás se uzavírá
jednou za dva dny, takže je to zatím otevřené období, ne mezera."*

**This skill never files a closing.** Staff file it on the kiosk or in the POS.
Asked to "udělat uzávěrku" with nothing filed, it computes a preview from
`get_open_period_payments` (or the POS export) and the drawer count the user
gives, labelled *"náhled, neodevzdáno"*.

### Step 2 — Gather the sources and state freshness

**Start with `investigate_closing`, then verify it.** It returns the equation,
findings and `difference_items` in one call, but it is analysis
(`../../shared/connectors.md`): each item is checked against `get_closing` and
`list_cash_operations` before it is stated. **Ask for the terminal slip total**
and pass it to `analyze_closing`: the slip is the only independent check of
card money. Which source wins is in `reference/closing-sources.md`; a
disagreement is itself a finding.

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
- **No payment split entered at all means expected cash is unknowable**, which
  is why Hospodskej stores it empty: *"Očekávanou hotovost nejde spočítat, v
  uzávěrce chybí karta i ostatní platby. Rozdíl proto neuvádím."*
- The opening base says where it came from: previous closing's count, morning
  count, configured float, or none.
- Stored expected cash off the recomputation by more than 2 haléře is a
  manual correction or an older formula; name which, with the recorded reason.

### Step 4 — Decompose the difference

**Every koruna lands in an item or in the remainder, and the parts sum to the
difference to the haléř, in code.** The order is fixed:

1. Hospodskej's own items, in its order: each rejected cash operation, the
   mirror difference not put into the drawer, a missing opening base.
2. Evidence-backed items from `reference/difference-items.md`, in the order
   given there. **An item needs a record that shows it** (a terminal total, a
   POS payment line, a cash operation, a fictitious-table total), not just a
   matching size.
3. **A candidate that fits by size but has no record is not subtracted.** It
   stands beside the remainder with its cheapest check.

The remainder is named with its size and direction: *"zbytek: chybí v kase
40 Kč"* or *"zbytek: přebývá v kase 120 Kč"*. A surplus with no other item is
reported the way Hospodskej reports it, as tips: *"Přebývá v kase 340 Kč
(spropitné)."* Items that explain more than the difference leave a remainder
pointing the other way (*"navíc přebývá 60 Kč"*).

*"Rozdíl v kase −740 Kč se skládá ze tří položek:*
*- zamítnutý výdej 200 Kč (zapsaný v 18:40), kasa s ním počítá, jako by peníze
zůstaly v kase: −200 Kč*
*- základ 500 Kč nejspíš není v napočtené hotovosti: −500 Kč*
*- zbytek, chybí v kase: −40 Kč. Ověření: rozpis po nominálech, zda nechybí dvě
dvacetikoruny."*

Hospodskej's own labels can carry who recorded an operation. **The reply
refers to an operation by kind, time and amount, never by the person.**

### Step 5 — Read the context: closer's explanation, manager's note

**The closer's explanation and the manager's note are context, not errors.**
The closer answers from a closed set (wording in
`reference/difference-items.md`); "neví" is a legitimate answer. The
explanation decides which check runs first; it is never proof and never a
fault, and "poznámka nesedí" is never written as a charge. When the data points
elsewhere, say what it shows and let the note stand:
*"Zavírající uvedl(a) „spropitné z kasy“. Data ukazují dvojí odečet QR 380 Kč;
spropitné to nevylučuje."*

### Step 6 — Look across closings

**Patterns are reported by shift or window, never by person.** Compare with the
previous closing (`compare_closings`) and scan the last 30 days for a remainder
that repeats in one direction, on one weekday or one kind of shift. Theft is
never stated as a cause:
*"Zbytek „chybí v kase“ se za 30 dní opakuje u 4 z 9 uzávěrek, všechny z
nedělních večerních směn. Doporučuji, aby to manažer prošel osobně."*
Then stop: personnel matters belong to the manager, in private.

### Step 7 — Hand over corrections, never make them

**Read-only, and nothing proposed may block the closer.** Each correction says
what to change, where in the Hospodskej app (by the screen's Czech name), and
what it does to the difference: the base or counted cash corrected by the
manager on the closing's detail, with a reason (audit trail kept); a Foodora
table marked as fictitious cash under "Sledované stoly"; a missing method
switched on under "Platební metody". Rejection of a cash operation is final; a
legitimate one is explained in the manager's approval note, which a mismatched
closing needs anyway.

A fix that would stop a closing from being filed is replaced by its
non-blocking version, and the reply says why: *"Povinná fotka terminálu před
odevzdáním by zavírajícího zablokovala. Navrhuji připomínku na kiosku a ranní
report, kde lístek chybí."*

## Approval gates

Read-only; nothing in a system changes. Per `../../shared/approval-gates.md`:
saving a venue fact into setup (*"náš terminál obsahuje i Qerko"*) needs a yes
after the user saw it. A message to staff about a difference is drafted only on
request, names no cause and no person, and the manager sends it. The approver
of anything recorded is asked, never inferred.

## Output

The reply, per `../../shared/replies.md`: a headline line, the breakdown table
(Položka | Částka | Doklad, at most 12 rows), the remainder and its check, then
*"Co změnit v aplikaci Hospodskej"*. The page
`report-output/uzaverka-<venue_id>-<YYYY-MM-DD>.html` follows
`../../shared/artifact-style.md`: freshness banner, equation table, breakdown
bar with the remainder as its own "zbytek" segment, figures block. The
`closing-record` (`../../shared/contracts/closing-record.md`) is saved as
`report-output/records/closing-<venue_id>-<YYYY-MM-DD>.json`. A drafted staff
message sits in `=== ZPRÁVA PRO TÝM — K ODESLÁNÍ ===`.

## Edge cases and failure modes

- **Two closings in one day.** Each is decomposed on its own window; the day
  line sums them and says so.
- **One closing over three days.** Revenue per day is information; the
  difference belongs to the window, not to any one day.
- **Rejection decided after filing.** A note, amount 0: it did not change the
  stored expected cash, so it does not change the difference.
- **Closer edited the POS figures** ("upraveno uživatelem"): context, not an
  error; show the edited and the POS value side by side.
- **Fictitious cash possibly counted twice** (retyped by hand and deducted
  automatically): an item of the warning's amount.
- **POS sync stopped at 21:30.** Revenue is partial and the surplus is not
  tips; freshness says so, and nothing is decomposed until the window is whole.
- **EUR in the drawer** or paper meal vouchers counted as cash: an item only
  with the rate or voucher count the closer recorded.
- **A large surplus** is decomposed before it is called tips: an unrecorded
  deposit or a cash bill keyed as card looks the same.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Files route: POS print/export + terminal settlement + drawer count; product items (rejected operations, mirror, base) only when the user's records show them |
| Terminal slip | Card checked against the POS only; "terminál neověřen" on the freshness line |
| Payment split | Expected cash unknowable; no difference stated |
| Drawer count | Expected cash only; "napočtená hotovost chybí" |
| Cash operations list | Payouts as stored on the closing; rejected items unverifiable, said so |
| Denomination count | Single-banknote candidates stay candidates |

## Chain position

Chain 3, `morning-venue-pulse`, runs this in **check mode**: Steps 1 to 4 only,
no questions, no terminal slip, no corrections, and it answers "is yesterday's
closing filed and decomposed?". Either mode hands over a `closing-record`
(`mode: check` or `full`) to `morning-report`.

## Reference files

| File | Load when |
|---|---|
| `reference/difference-items.md` | Step 4, always, before any item is named |
| `reference/closing-sources.md` | Step 2, whenever two sources are read, or one is missing |
| `../../shared/gastro-domain.md` | Before Step 3: the closing equation and the venue setup |
| `../../shared/absent-is-not-zero.md` | Step 1 and every freshness line |
| `../../shared/computed-figures.md` | Step 3, before any figure |
| `../../shared/approval-gates.md` | Steps 6 and 7 |
| `../../shared/contracts/closing-record.md` | When saving the record |
