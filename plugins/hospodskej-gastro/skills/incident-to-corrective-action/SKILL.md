---
name: incident-to-corrective-action
description: "Runs the food-safety chain end to end for a restaurant, café or bar: writes up the incident against the venue's own rule, places every suspect portion across five places and contains it, searches history at the moment of writing to say whether the last fix held, then, once the responsible person has approved the incident, finds the cause on one clock-checked timeline with ranked candidate chains and drafts the corrective-action plan, closing on a guest reply that goes out only after its redaction diff was reviewed. Stops at each gate and says where it stopped. Use when someone says \"projdi incident až po nápravné opatření\", \"udělej z toho celé nápravné opatření\", \"incident a příčina\", \"host si stěžoval, vyřeš to celé\", \"run the incident chain\", \"incident to corrective action\"."
compatibility: "Requires none. Chains incident-writeup and root-cause and reads what they read: the Hospodskej connector when live (wiki, invoices, stock movements, prep tasks, recipes, shifts, sales), otherwise the venue's files, photos and sheets. Hospodskej keeps no temperature log, so readings come from the venue's own records. Never invents a rule, never correlates across clocks it could not align, and nothing reaches a guest without a person sending it."
---

# Incident to corrective action

Chain 2. `incident-writeup` → `root-cause`. Load each member before its steps:
a chain that works from memory of its members drops their rules. This file
holds only the order, the gates and the hand-offs.

**Quick start**

→ Safety first; the incident against a cited rule; Gate 1: it is approved
→ Ranked candidate chains, corrective-action plan
→ Gate 2: guest reply reviewed through its redaction diff; a person sends

## Inputs

The report: the person in chat, a guest e-mail or review, a staff note, a
photo. Everything else is what the two members read.

## The six steps

**1. Safety line and the incident.** Load `../incident-writeup/SKILL.md`. The
incident is captured, cited or blocked as `requirement_not_located`, scoped,
and contained across all five places.

**2. History at write time.** Still `incident-writeup`: the search runs now;
notifications are drafted, none sent. The register row is written on the
user's yes, as `awaiting_approval` or `blocked`.

**Gate 1.** *"Zastaveno u brány 1, po kroku 2: incident je návrh. Než začnu
hledat příčinu, potřebuji, aby odpovědná osoba potvrdila, co se našlo,
pravidlo, rozsah a zadržení. Kdo incident schvaluje?"* Finding a missing rule
does not pass the gate, the person's approval does.

**3. Clocks and patterns.** Load `../root-cause/SKILL.md`; its Steps 2 and 3.

**4. Ranked candidate chains**, one cheapest discriminating test.

**5. Corrective-action plan**, the effectiveness check empty on purpose.

**6. Guest reply**, when there is a guest, with its redaction diff, then
**Gate 2**. The register row gains the investigation fields.

## Gates

| Gate | Where | What it protects |
|---|---|---|
| 1 | After step 2 | The responsible person approves the finding, the rule, the scope and the containment |
| 2 | After step 6 | The manager reviews the redaction diff (no staff names, no internal costs, the finding not softened) and decides the remedy; a person sends |

Both per `../../shared/approval-gates.md`.

## Resuming

The chain's state lives in
`report-output/records/incident/<venue_id>_<incident_ref>.yaml`
(`approval_state`), the register row `<venue_id>_<incident_ref>`,
`napravna-opatreni-<incident_ref>-v<n>.docx` and
`odpoved-hostovi-<incident_ref>-v<n>.docx` with the diff and the redaction log.
On *"pokračuj v incidentu 2026-0042"*: read the record and the row, name the
gate reached (*"Incident je schválený, plán je hotový, odpověď hostovi čeká na
kontrolu rozdílů."*), and continue. Nothing is redone that a person already
approved.

## Output

What the two members print, per `../../shared/replies.md`. **The chain writes
no register row of its own**; the register is reported once, at the end.

## Edge cases and failure modes

- **Nobody can approve tonight.** The chain stops at gate 1 with everything
  saved; containment is not delayed by the gate.
- **Two candidates tied.** The plan's first action is the test that separates
  them.
- **No guest involved.** Gate 2 does not apply; the chain closes on the plan.
- **The cause points at the supplier.** Continue in
  `incident-to-alternate-supplier`; this chain does not draft price requests.

## Degradation

As in each member. A missing HACCP plan blocks at step 1, with containment
and history still run.

## Chain position

**This is Chain 2 itself.** When the leading cause is purchased goods and not
tied, Chain 5 (`incident-to-alternate-supplier`) takes over from step 4.

## Reference files

Both members' `SKILL.md`, at the steps named above;
`../../shared/contracts/incident.md` for the hand-off and what blocks root
cause.
