---
name: event-inquiry-intake
description: "Reads an event or catering inquiry in whatever shape it arrived (an email thread with the real requirement four messages down, a web form, a phone note, a WhatsApp screenshot, a PDF brief) into one intake form (date, time, headcount, event type, diets and allergens per guest group, budget, contact role, deadlines), every field citing its source. Keeps what was never stated apart from what was stated two ways, never averages a headcount range and never infers an allergen. Checks capacity (rooms, seats, kitchen, staff on the date, conflicting akce, displaced regular trade) before asking anything, drafts the questions as a sendable Czech email, and gives a provisional take / decline naming the question that would change it. Recommends, never decides; silence shows as stale, never closed. Use when someone says \"přišla poptávka na akci\", \"firemní večírek pro 60 lidí\", \"chtějí u nás svatbu\", \"vezmeme to?\", \"co chybí v poptávce\", \"an event inquiry came in\", \"should we take this booking\"."
compatibility: "Requires none. Reads the Hospodskej connector where live: list_events (akce already on the date), list_shifts and list_shift_templates (staff planned on the date), get_restaurant_info (opening hours), get_revenue and get_sales_forecast (what the same evening normally earns). Hospodskej has no banquet or catering model, so comparables come from the venue's own past offers and from data-consolidate. Without a connector it runs on the pasted or uploaded inquiry and the venue setup, and every check it could not run is named in the recommendation."
---

# Event Inquiry Intake

An event inquiry is a guest asking *can you do our evening, and what would it
cost?* It never arrives in one shape: a company PDF brief, four emails from a
bride with the real headcount in the third, a waiter's note "volala paní,
sobota, 30 lidí" on the back of a ticket, a WhatsApp screenshot cut off
mid-sentence.

Answered from memory between services, the same three things go wrong. The
form says 60, the email 40-50, and the 45-seat salonek is too small on the
night. "Jedna kolegyně
nejí lepek" becomes a gluten-free menu without anyone asking whether it is
coeliac disease, or the allergy question is never asked at all. And the guest
goes quiet, the inquiry ages in an inbox, and a December Saturday is lost, or
held for nobody.

This skill does the extraction, the capacity check and the questions, and
gives a provisional take / decline. **No menu, no price, no costing**: those
are `event-quote`'s, after the manager has decided to take it.

**Quick start**

```
→ Look in ## Otevřené poptávky first. Resume a paused inquiry, never start it over
→ Everything the guest sent is ONE inquiry, however many messages and attachments
→ Extract into the intake form; every field cites its message, form field or page
→ A headcount range stays a range. Never averaged
→ Allergens only as the guest named them. Never inferred, always asked
→ Two registers: never stated, and stated two ways
→ Capacity FIRST. A hard stop on stated facts ends here, before any question
→ Questions back as a sendable Czech email, numbered
→ Provisional take / decline now, naming the question that would change it
→ Answers re-enter at extraction. Silence makes it stale, never closed
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says, and read its `## Otevřené poptávky` block before anything else.

| Input | Source | Form |
|---|---|---|
| The inquiry | Pasted thread, web form export, phone note, screenshot, company brief | Text, PDF, DOCX, image |
| Rooms with seated / standing capacity, kitchen limits, opening hours, event policy (deposit, minimum spend, service charge) | Venue setup | Config |
| Open and closed inquiries | `## Otevřené poptávky`, `## Uzavřené poptávky`, the saved forms | Lines, YAML |
| Akce already on the date | `list_events`, window = the event date(s) | Connector |
| Staff planned on the date | `list_shifts` for that date, `list_shift_templates` | Connector |
| What the same evening normally earns | `get_revenue` (same weekday, recent weeks and last year), `get_sales_forecast` | Connector |
| Comparable past events at actual cost | The venue's own past offers, plus `data-consolidate` | Files, venue-dataset |
| Stale interval | `GASTRO_EVENT_STALE_DAYS`, else setup, else 5 days labelled as the default | Env, config |

## Workflow

### Step 1 — Find it, or resume it

**Look for the guest, the date or the inquiry id in `## Otevřené poptávky`
before building anything.** If it is there, open the saved form and continue
at its `paused_at_step`; a new chat that pastes only *"odpověděli: bude jich
48 a do půlnoci"* is enough. The first line says so: *"Navazuji na poptávku
POP-20261217-01 (firemní večírek, 23. 1.), čekala na odpovědi hosta."* Every
run also checks each open line's `stale_after` against today.

### Step 2 — Ingest as one inquiry

**Every message, form and attachment from one guest about one event is one
inquiry**, one form with several `source_documents`. A revised request links
`supersedes`; there are never two live forms for one event. Read
`reference/inquiry-formats.md`.

### Step 3 — Extract, citing every field

**Every field carries where it came from**, so the manager can check it
without re-reading twelve emails.

- **Headcount as stated.** "40 až 50" is `min: 40, max: 50`, never 45. "Cca
  50" is 50 with the verbatim kept; no range is invented around it.
- **Event type** maps to `raut`, `sit_down`, `finger_food`, `drinks_package`,
  `mixed` only when the words say so. "Něco na zub a pití" is `other`.
- **Budget with its basis.** "Do 900 Kč na hlavu" says nothing about DPH or
  drinks: `vat_basis: unstated`, `includes_drinks: null`, both asked.
- **Contact role**, because the writer is often not the decider: *"office
  manager, schvaluje jednatel"*. And every deadline the guest named.

**Allergens are never inferred.** *"Jedna kolegyně nejí lepek"* stays a
dietary note and becomes a question (celiakie, nebo preference?). *"Alergie na
ořechy"* gets no code until the guest says arašídy (5) or skořápkové plody
(8). Vegan is a diet. An inquiry that mentions no allergies has
`allergy_question_state: not_asked`, which is not "no allergies": the
allergy question is always asked.

### Step 4 — Two registers

**"Never stated" and "stated two ways" are different problems.** The first
needs a question; the second needs the guest to choose, and both values stay
visible until they do. Never resolve 60 vs 40-50 to the later message or the
larger number. Each entry says why it matters here: *"salonek má 45 míst;
60 osob jde jen ve velkém sále"*.

### Step 5 — Check capacity before asking anything

**Rooms, seats, standing room, kitchen, staff on the date, conflicting akce
and the regular trade it would displace**, each against what the guest
stated, with evidence. Read `reference/take-or-decline.md`.

**A hard stop on stated facts ends the sequence here**, with a decline or
take-with-changes recommendation and its reason, before any question goes
out: 80 seated in a venue whose largest room seats 50, the date taken by an
exclusive akce, a day the venue is closed. The manager can override it, and
**only stated facts qualify**: a limit reachable only through a missing field
is a question, not a stop.

*"Kapacita: salonek 45 míst k sezení, raut pro 40-50 osob se vejde ve stoje.
Rozpis směn na 23. 1. ještě není, personál nejde ověřit. V list_events na ten
den žádná akce."*

### Step 6 — Draft the questions as an email

**One short Czech email the manager can send today, numbered, in the order a
person would ask**, with enough context to answer without scrolling back. A
list of field names is a to-do list; an email gets an answer.

```
=== E-MAIL HOSTOVI — K ODESLÁNÍ ===
Dobrý den, paní Králová,

děkujeme za poptávku večírku na sobotu 23. 1. Rádi vám pošleme nabídku,
potřebujeme jen upřesnit čtyři věci:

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
date (`../../shared/replies.md`). Bracketed lines are the manager's: the
skill never promises a hold or a deadline. Keep the email word for word in
`open_questions`, numbered as in the text.

### Step 7 — Provisional take / decline

**Recommend now, on what is known; never wait for the answers.** Score against
capacity, the regular trade the date would displace, and **the actual cost of
comparable past events**, not list prices. Name the question that would change
the call:

*"Předběžně: brát. Změnilo by to otázka 1: při 60 osobách jen velký sál, který
v sobotu večer vytlačí běžné hosty; pak doporučuji jiný termín. A otázka 4:
900 Kč s DPH včetně volného pití je pod nákladem podobné akce z listopadu
2025."*

**Recommend, never decide.** The skill does not know the relationship or the
quiet January that makes a thin event worth it. Declining can be the win; the
reference says when.

### Step 8 — Save, and handle answers and silence

**Save the form and write its line under `## Otevřené poptávky`**, per
`../../shared/contracts/event-intake-form.md`, with `paused_at_step`,
`waiting_on` and `stale_after`. Name where, only after the save succeeded.

**An answer is new source material: it re-enters at Step 3**, with its own
source, shrinks the registers, and Step 7 re-scores. Where the call flips, say
so and why. A G2 ruling given before the flip lapses (`decision_reset`) and G2
is asked again, naming the change.

**Silence shows, it never decides.** After the stale interval (from
`questions_sent_at`, else `received_at`, saying which), the inquiry surfaces
with its open questions and provisional call: *"POP-20261217-01 čeká 6 dní na
odpověď hosta (otázky 1-4). Akce je za 34 dní. Připomenout, nabídnout
s výhradami, nebo uzavřít? Rozhodnete vy."* Nothing is closed or declined
because a guest went quiet, and a decided inquiry is never surfaced as stale.

## Approval gates

Per `../../shared/approval-gates.md`:

- **G1: the manager sends the questions.** No send tool is called. When they
  say they sent it, record `questions_sent_at` and `questions_sent_by`, the
  name asked, never taken from the account.
- **G2: the manager confirms take or decline.** The form always leaves this
  skill with `approval_state: draft` and `decision: null`; only the manager's
  words set `decision`. Ask *"Koho mám uvést jako schvalovatele?"*
- **No date is held.** A tentative booking is the manager's, in their
  reservation system.
- **After a decline at G2**, a short polite decline email can be drafted on
  request, in its own outbound block, with the alternative the manager chose.

## Output

Per `../../shared/replies.md`, in Czech: three lines (what came in, the call,
who it waits on); the form as a field table (field, value, source), never
raw YAML; both registers; the capacity check with evidence; the email in its
block, in full; the call with what would change it; stale inquiries. Saved: `poptavky/<inquiry_id>.intake.yaml` (or a file on
the setup artifact) and the setup line. "Uloženo" only after success.

## Edge cases and failure modes

- **Two guests want the same date**: the conflict check names the other
  inquiry by id, internally; the guest's email never mentions it.
- **Children**: their own guest group and headcount; priced by `event-quote`.
- **Own cake or wine**: an extra under the venue's policy (dortovné, korkovné).
- **The guest asks for a price in the first email**: the offer follows the
  answers; no price here, not even "zhruba".
- **The event date passed and the inquiry is still open**: shown with the
  date; the manager closes it. Never auto-closed.
- **The guest sends ID or bank details**: not repeated, not stored
  (`../../shared/secrets-and-rates.md`).

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Conflicts and staff from the setup or the manager; the reasoning says *"list_events a list_shifts v této relaci nejsou"* |
| `list_shifts` empty for the date | *"Rozpis směn na ten den ještě není"*: unknown, never "no staff" |
| Room capacities in setup | Capacity `unknown`; the recommendation says it is capacity-free |
| Past offers, cost history | No comparables; profitability not scored, and said so |
| `get_revenue` / `get_sales_forecast` | The displaced regular trade is unknown, said so |
| `GASTRO_EVENT_STALE_DAYS` | 5 days, printed as the default, not venue-set |
| Artifact tool | `venue-setup.md` and `poptavky/` in the working folder |

## Chain position

**Chain 1, `event-inquiry-to-quote`**, steps 1 to 4 and every re-entry of a
guest answer. Hands over the **event-intake-form**
(`../../shared/contracts/event-intake-form.md`) to `data-consolidate` for
comparables and to `event-quote` for pricing. The chain pauses here for days.

## Reference files

| File | Load when |
|---|---|
| `reference/inquiry-formats.md` | Steps 2 and 3: the five arrival shapes, one inquiry from many pieces, revisions and `supersedes` |
| `reference/take-or-decline.md` | Steps 5 and 7: capacity checks, comparables at actual cost, the provisional call, why declining can be the win |
| `../../shared/contracts/event-intake-form.md` | Step 8 and on resume: the shape and the setup line |
| `../../shared/computed-figures.md` | Step 7: every comparable cost and margin computed in code |
| `../../shared/approval-gates.md` | G1 and G2 |
