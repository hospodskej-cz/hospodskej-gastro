---
name: breakdown-to-morning-report
description: "Runs the chain from a machine stopping in a restaurant, café or bar to that stoppage appearing in the next morning report: safety line first, ranked likely causes with the cheapest test, food at risk handed to incident-writeup, tonight's 86 list and workaround, the service call drafted, then a pause while a person works on the machine, and the outage record handed to morning-report exactly as written, with no reshaping. An ongoing outage reaches the report with an empty duration, never 0, and an unconfirmed cause reaches it labelled as unconfirmed. Use when someone says \"nejede myčka, ať je to ráno v reportu\", \"porucha a ranní report\", \"zapiš poruchu do přehledu\", \"konvektomat odešel, zaznamenej to\", \"run the breakdown chain\", \"breakdown to morning report\"."
compatibility: "Requires none. Chains equipment-breakdown and morning-report and reads what they read. Hospodskej models no equipment records, so service history comes from the venue's own service book, technician reports, service invoices and photos; the outage record files are the only outage log the report has. Safety comes before any diagnosis, and nothing is written to Hospodskej or sent to a technician without a person."
---

# Breakdown to morning report

Chain 4. `equipment-breakdown` → `morning-report`. Load each member before its
steps: a chain that works from memory of its members drops their rules.

**Quick start**

→ Safety line first, always; then ranked causes, food at risk, tonight, service call
→ Pause: a person works on the machine
→ Outage record written or updated; still down = duration empty
→ The morning report reads the record unchanged; counted once

## Inputs

The breakdown: the person in chat, a staff message, a photo. Everything else
is what the two members read.

## The six steps

**1. Safety line and capture.** Load `../equipment-breakdown/SKILL.md`. The
hazard instruction (if any) and the standard line open the output, before
anything sends a person towards the machine.

**2. Evidence and ranked causes**; uncited causes labelled *"odhad"*.

**3. Food, service, call.** Cold or hot holding down → the window above the
venue's limit → `incident-writeup`. Tonight's 86 list and workaround, the
service call drafted. The first outage record is written now,
`technician_step: pending`.

**4. The pause.** **This is a pause by nature, not a gate the plugin
enforces.** Say it in one line: *"Čekám, až se technik nebo obsluha vrátí od
stroje; záznam o poruše je uložený jako nepotvrzený."*

**5. The record updated.** When the person comes back: the confirmed or
corrected cause, `diagnosis_state`, `technician_step: confirmed`, `ended_at`
if it runs again (the duration computed in code), and who confirmed it,
asked. The same file is overwritten. If the report runs first, the record
goes in as it stands, labelled.

**6. Into the morning report.** Load `../morning-report/SKILL.md`. It reads
`report-output/records/outage/*.yaml` for the business day **exactly as
written**, under the rules in `../../shared/contracts/outage-record.md`.

## Gates

| Gate | Where | What it protects |
|---|---|---|
| Safety order | Step 1, every output | Nothing that sends someone to the machine comes before the safety line |
| Pause | Step 4 | Nothing is presented as diagnosed while a person is still finding out |
| Record confirmed | Step 5 | Until whoever worked on the machine or the manager confirms the record, the report labels the cause unconfirmed |

The service call and any wiki update are drafts a person sends or makes
(`../../shared/approval-gates.md`).

## The hand-off is the chain's whole risk

No step sits between the record and the report. Two fields carry the weight:
**`duration_minutes` is empty while the machine is down, never 0**, and
**`safety_flagged` missing is unknown, never false**.

**Counted once.** One stoppage is one `outage_ref`, also when two people
report it. For a POS or card-terminal outage, the gap in the sales data and
the outage record are the same event, matched on `equipment_id` and
`started_at` within the same business day and printed as one line, saying
*"spárováno s výpadkem v datech pokladny, započteno jednou"*.

## Resuming

The outage record is the state. On *"myčka už jede"* in a new chat: find the
record for that equipment with `ended_at` empty, ask when it ran again and
what the technician found, compute the duration, overwrite the file.

## Output

What `equipment-breakdown` prints, per `../../shared/replies.md`.

## Edge cases and failure modes

- **Nobody came back to confirm.** `technician_step: pending` beside the
  cause in the report; never quietly promoted to confirmed.
- **Record folded in straight away** ("dej to do reportu hned").
  `technician_step: skipped`, said in one line.

## Degradation

As in each member. If the morning report does not run, the record waits in
`report-output/records/outage/`.

## Chain position

**This is Chain 4 itself.** Food at risk branches to `incident-writeup`.

## Reference files

Both members' `SKILL.md`, at the steps named above;
`../../shared/contracts/outage-record.md` for steps 3, 5 and 6.
