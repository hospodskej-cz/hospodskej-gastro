---
name: event-inquiry-intake
description: "Reads an event or catering inquiry in whatever shape it arrived (an email thread with the real requirement four messages down, a web form, a phone note, a WhatsApp screenshot, a PDF brief) into one intake form (date, time, headcount, event type, diets and allergens per guest group, budget, contact role, deadlines), every field citing its source. Keeps what was never stated apart from what was stated two ways, never averages a headcount range and never infers an allergen. Checks capacity (rooms, seats, kitchen, staff on the date, conflicting akce, displaced regular trade) before asking anything, drafts the questions as a sendable Czech email, and gives a provisional take / decline naming the question that would change it. Recommends, never decides; silence shows as stale, never closed. Use when someone says \"přišla poptávka na akci\", \"firemní večírek pro 60 lidí\", \"chtějí u nás svatbu\", \"vezmeme to?\", \"co chybí v poptávce\", \"an event inquiry came in\", \"should we take this booking\"."
compatibility: "Requires none. Reads the Hospodskej connector where live: list_events (akce already on the date), list_shifts and list_shift_templates (staff planned on the date), get_restaurant_info (opening hours), get_revenue and get_sales_forecast (what the same evening normally earns). Hospodskej has no banquet or catering model, so comparables come from the venue's own past offers and from data-consolidate. Without a connector it runs on the pasted or uploaded inquiry and the venue setup, and every check it could not run is named in the recommendation."
---

# Event Inquiry Intake

Turns an inquiry in any shape into one form, a set of questions and a
provisional take / decline. **No menu, no price, no costing**: those are
`event-quote`'s, after the manager has decided to take it.

**Quick start**

```
→ Resume a paused inquiry, never start it over. One guest, one event = ONE form
→ Every field cites its source; ranges stay ranges; allergens never inferred
→ Capacity first; then questions as a Czech email and a provisional take / decline
→ Answers re-enter at extraction. Silence makes it stale, never closed
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says, and read its `## Otevřené poptávky` block before anything else.

| Input | Source |
|---|---|
| The inquiry | Pasted thread, web form export, phone note, screenshot, company brief |
| Rooms with seated / standing capacity, kitchen limits, opening hours, event policy (deposit, minimum spend, service charge) | Venue setup |
| Akce already on the date | `list_events`, window = the event date(s) |
| Staff planned on the date | `list_shifts` for that date, `list_shift_templates` |
| What the same evening normally earns | `get_revenue` (same weekday, recent weeks and last year), `get_sales_forecast` |
| Comparable past events at actual cost | The venue's own past offers, plus `data-consolidate` |

## Workflow

### Step 1 — Find it, or resume it

**Look for the guest, the date or the inquiry id in `## Otevřené poptávky`.**
If it is there, open the saved form, continue at its `paused_at_step`, and say
so first: *"Navazuji na poptávku POP-20261217-01 (firemní večírek, 23. 1.),
čekala na odpovědi hosta."* Every run also checks each open line's
`stale_after` against today.

### Step 2 — Ingest as one inquiry

**Every message, form and attachment from one guest about one event is one
form.** Read `reference/inquiry-formats.md`.

### Step 3 — Extract, citing every field

**Fill the form exactly as `../../shared/contracts/event-intake-form.md` says**:
the headcount as stated ("40 až 50" is never 45, and no range is invented
around "cca 50"), the budget with its DPH and drinks basis, the contact role
(the writer is often not the decider), every deadline the guest named.

**Allergens are never inferred and always asked**: "nejí lepek" becomes a
question (celiakie, nebo preference?). An inquiry that mentions no allergies
has `allergy_question_state: not_asked`, which is not "no allergies".

### Step 4 — Two registers

**"Never stated" needs a question; "stated two ways" needs the guest to
choose**, and both values stay visible until they do. Never resolve 60 vs
40-50 to the later message or the larger number. Each entry says why it
matters here: *"salonek má 45 míst; 60 osob jde jen ve velkém sále"*.

### Step 5 — Check capacity before asking anything

**Each limit against what the guest stated, with evidence**, as
`reference/take-or-decline.md` says.

**A hard stop on stated facts ends the sequence here**, with a decline or
take-with-changes recommendation and its reason, before any question goes
out: 80 seated against a largest room of 50, the date taken by an exclusive
akce, a day the venue is closed. The manager can override it. A limit
reachable only through a missing field is a question, not a stop.

*"Kapacita: salonek 45 míst k sezení, raut pro 40-50 osob se vejde ve stoje.
Rozpis směn na 23. 1. ještě není, personál nejde ověřit. V list_events na ten
den žádná akce."*

### Step 6 — Draft the questions as an email

**One short Czech email the manager can send today, numbered**, with enough
context to answer without scrolling back; never a list of field names.

```
=== E-MAIL HOSTOVI — K ODESLÁNÍ ===
Dobrý den, paní Králová,

děkujeme za poptávku večírku na sobotu 23. 1. Rádi vám pošleme nabídku,
potřebujeme jen upřesnit:

1. Počet hostů: v e-mailu píšete 40 až 50, ve webovém formuláři 60. S jakým
   počtem máme počítat? Stačí rozpětí.
2. Má někdo z hostů alergii nebo intoleranci? U kolegyně, která nejí lepek:
   jde o celiakii, nebo o preferenci?
3. Do kolika hodin večírek plánujete?
4. Je částka 900 Kč na osobu myšlená včetně DPH a včetně nápojů?

Po vaší odpovědi vám pošleme nabídku [do kdy: doplňte].
[Pokud chcete termín předběžně podržet, doplňte do kdy.]

S pozdravem
[jméno], Bistro U Lípy
=== KONEC ===
```

Re-read the block alone and reject it if it holds internal figures, staff
availability, revenue, another guest's name or another inquiry for the same
date. Bracketed lines are the manager's: the skill never promises a hold or a
deadline.

### Step 7 — Provisional take / decline

**Recommend now, on what is known; never wait for the answers, never
decide.** Score against capacity, the regular trade the date would displace,
and **the actual cost of comparable past events**, not list prices. Name the
question that would change the call:

*"Předběžně: brát. Změnila by to otázka 1: při 60 osobách jen velký sál, který
v sobotu večer vytlačí běžné hosty; pak doporučuji jiný termín. A otázka 4:
900 Kč s DPH včetně volného pití je pod nákladem podobné akce z listopadu
2025."*

### Step 8 — Save, and handle answers and silence

**Save the form and write its line under `## Otevřené poptávky`**, per
`../../shared/contracts/event-intake-form.md`.

**An answer re-enters at Step 3** with its own source, shrinks the registers,
and Step 7 re-scores. Where the call flips, say so and why; an earlier G2
ruling lapses (`decision_reset`) and G2 is asked again.

**Silence shows, it never decides.** After `stale_after` (the contract says how
`event_stale_days` sets it) the inquiry surfaces with its open questions and
provisional call: *"POP-20261217-01 čeká 6 dní na odpověď hosta (otázky 1-4).
Akce je za 34 dní. Připomenout, nabídnout s výhradami, nebo uzavřít?
Rozhodnete vy."* A decided inquiry is never surfaced as stale.

## Approval gates

Per `../../shared/approval-gates.md`:

- **G1: the manager sends the questions**, and the form records when and who.
- **G2: the manager confirms take or decline.** The form leaves this skill as
  `draft` with `decision: null`; only the manager's words set it.
- **No date is held.** A tentative booking is the manager's, in their
  reservation system.
- **After a decline at G2**, a short polite decline email can be drafted on
  request, in its own outbound block, with the alternative the manager chose.

## Output

Per `../../shared/replies.md`: three lines (what came in, the call, who it
waits on); the form as a field table with sources; both registers; the
capacity check with evidence; the email in full; the call with what would
change it; stale inquiries. The form is saved as the contract says.

## Edge cases and failure modes

- **Two guests want the same date**: the conflict check names the other
  inquiry by id, internally only.
- **Children**: their own guest group and headcount; priced by `event-quote`.
- **Own cake or wine**: an extra under the venue's policy (dortovné, korkovné).
- **The guest asks for a price in the first email**: no price here, not even
  "zhruba"; the offer follows the answers.
- **The event date passed and the inquiry is still open**: shown with the
  date; the manager closes it.
- **ID or bank details from the guest**: not repeated, not stored.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Conflicts and staff from the setup or the manager; the reasoning says *"list_events a list_shifts v této relaci nejsou"* |
| Room capacities in setup | Capacity `unknown`; the recommendation says it is capacity-free |
| Past offers, cost history | Profitability not scored, and said so |
| `get_revenue` / `get_sales_forecast` | The displaced regular trade is unknown, said so |

## Chain position

**Chain 1, `event-inquiry-to-quote`**, steps 1 to 4 and every re-entry of a
guest answer. Produces the **event-intake-form** for `event-quote`.

## Reference files

- `reference/inquiry-formats.md`: Steps 2 and 3
- `reference/take-or-decline.md`: Steps 5 and 7
- `../../shared/contracts/event-intake-form.md`: Steps 3 and 8, and on resume
