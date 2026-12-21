---
name: breakdown-to-morning-report
description: "Runs the chain from a machine stopping in a restaurant, café or bar to that stoppage appearing in the next morning report: safety line first, ranked likely causes with the cheapest test, food at risk handed to incident-writeup, tonight's 86 list and workaround, the service call drafted, then a pause while a person works on the machine, and the outage record handed to morning-report exactly as written, with no reshaping. An ongoing outage reaches the report with an empty duration, never 0, and an unconfirmed cause reaches it labelled as unconfirmed. Use when someone says \"nejede myčka, ať je to ráno v reportu\", \"porucha a ranní report\", \"zapiš poruchu do přehledu\", \"konvektomat odešel, zaznamenej to\", \"run the breakdown chain\", \"breakdown to morning report\"."
compatibility: "Requires none. Chains equipment-breakdown and morning-report and reads what they read. Hospodskej models no equipment records, so service history comes from the venue's own service book, technician reports, service invoices and photos; the outage record files are the only outage log the report has. Safety comes before any diagnosis, and nothing is written to Hospodskej or sent to a technician without a person."
---

# Breakdown to morning report

Chain 4. `equipment-breakdown` → `morning-report`.

A machine that died at 19:10 on Saturday is a crisis on Saturday and a
rumour by Monday. Without this chain the morning report shows a soft
Saturday with no reason, the owner asks why the bar took less, and nobody
connects it to forty minutes of hand-washed glasses. With it, the stoppage,
what came off the menu and what is still broken are in the report the
manager reads before opening.

**Quick start**

→ Safety line first, always
→ Capture, evidence, ranked causes with the cheapest test
→ Food at risk → `incident-writeup`; tonight's 86 list and workaround; service call drafted
→ Pause: a person works on the machine
→ Outage record written or updated; still down = duration empty
→ The morning report reads the record unchanged; counted once

## Inputs

| Input | Source | Form |
|---|---|---|
| The breakdown | The person in chat, a staff message | Conversation, photo |
| Service history, manual | Service book, technician reports, service invoices, wiki | Files, connector |
| Everything else | What the two members read | See each member |

## The six steps

**1. Safety line and capture.** Load `../equipment-breakdown/SKILL.md`
before this step: a chain that works from memory of its members drops their
rules. The hazard instruction (if any) and the standard line open the
output, before anything sends a person towards the machine.

**2. Evidence and ranked causes.** The technician's words verbatim, the
error code against the manual page, this unit's history then the same
model's, photos described. Each cause with evidence, first check, expected
fix; uncited causes labelled *"odhad"*.

**3. Food, service, call.** Cold or hot holding down → the window above the
venue's limit → `incident-writeup`. Tonight's 86 list (confirmed by the chef
or bar lead) and workaround. The service call drafted, `DRŽENO` without a
contact. The first outage record is written now, `technician_step: pending`.

**4. The pause.** A person is working on the machine. **This is a pause by
nature, not a gate the plugin enforces**: the chain has nothing to do until
they come back with what they found. Say it in one line: *"Čekám, až se
technik nebo obsluha vrátí od stroje; záznam o poruše je uložený jako
nepotvrzený."*

**5. The record updated.** When the person comes back: the confirmed or
corrected cause, `diagnosis_state`, `technician_step: confirmed`, `ended_at`
if it runs again (the duration computed in code), and who confirmed it,
asked. The same file is overwritten. If the report runs first, the record
goes in as it stands, labelled.

**6. Into the morning report.** Load `../morning-report/SKILL.md` before
this step. It reads `report-output/records/outage/*.yaml` for the business day **exactly
as written**: an ongoing outage leads the exceptions and is left out of any
minutes total with that exclusion stated; a safety flag goes into the safety
lines; an advisory cause prints as *"pravděpodobná příčina (neověřeno)"*;
minutes are priced only with `GASTRO_OUTAGE_COST_PER_HOUR`.

## Gates

| Gate | Where | What it protects |
|---|---|---|
| Safety order | Step 1, every output | No step that sends someone to the machine comes before the safety line |
| Pause | Step 4 | Nothing is presented as diagnosed while a person is still finding out |
| Record confirmed | Step 5 | The person who worked on the machine or the manager confirms the record; until then the report labels the cause unconfirmed (`technician_step` beside it) |

The service call and any wiki update are drafts a person sends or makes
(`../../shared/approval-gates.md`).

## The hand-off is the chain's whole risk

`equipment-breakdown` writes the outage record in **exactly** the shape
`morning-report` prints (`../../shared/contracts/outage-record.md`), with no
step in between. Any reshaping is where a stoppage gets counted twice or
lost. Two fields carry the weight: **`duration_minutes` is empty while the
machine is down, never 0**, and **`safety_flagged` missing is unknown, never
false**.

**Counted once.** One stoppage is one `outage_ref` (venue, equipment, start
time); an update overwrites it. For a POS or card-terminal outage, the gap in
the sales data and the outage record describe the same event: the report
matches them on `equipment_id` and `started_at` within the same business day
and prints one line, saying *"spárováno s výpadkem v datech pokladny,
započteno jednou"*.

## Resuming

The outage record is the state. On *"myčka už jede"* in a new chat: find the
record for that equipment with `ended_at` empty, ask when it ran again and
what the technician found, compute the duration, overwrite the file. Nothing
else is redone.

## Output

Per `../../shared/replies.md`: the safety lines, ranked causes with the
cheapest test, food at risk and its hand-off, tonight's 86 list and
workaround, the service call in its outbound block, a figures block for
durations and counts (`../../shared/computed-figures.md`), the outage record
saved and summarised. The next morning, the report carries the stoppage in
its exceptions.

## Edge cases and failure modes

- **Still down at report time.** Duration empty, leads the exceptions,
  excluded from minute totals with the exclusion stated.
- **Nobody came back to confirm.** `technician_step: pending` beside the
  cause in the report; never quietly promoted to confirmed.
- **Record folded in straight away** ("dej to do reportu hned").
  `technician_step: skipped`, said in one line.
- **Food was at risk.** The report points to the incident; it does not judge
  the food.
- **Two people report the same stoppage.** Same equipment and start time,
  same `outage_ref`; one record.

## Degradation

| Not available | What happens |
|---|---|
| Service history or manual | Causes from symptoms and photos, labelled; coverage stated |
| Outage cost rate | Minutes only in the report |
| Morning report not run | The record waits in `report-output/records/outage/`; nothing is lost |
| Hospodskej connector | Both members run on files and the conversation |

## Chain position

**This is Chain 4 itself.** Members: `equipment-breakdown`,
`morning-report`. Food at risk branches to `incident-writeup`.

## Reference files

| File | Load when |
|---|---|
| `../equipment-breakdown/SKILL.md` | Before steps 1 to 3 and 5 |
| `../morning-report/SKILL.md` | Before step 6 |
| `../../shared/contracts/outage-record.md` | Steps 3, 5 and 6: the shape that is never reshaped |
| `../../shared/approval-gates.md` | Before asking anyone to confirm the record |
