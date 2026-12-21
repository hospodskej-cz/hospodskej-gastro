---
name: incident-to-corrective-action
description: "Runs the food-safety chain end to end for a restaurant, café or bar: writes up the incident against the venue's own rule, places every suspect portion across five places and contains it, searches history at the moment of writing to say whether the last fix held, then, once the responsible person has approved the incident, finds the cause on one clock-checked timeline with ranked candidate chains and drafts the corrective-action plan, closing on a guest reply that goes out only after its redaction diff was reviewed. Stops at each gate and says where it stopped. Use when someone says \"projdi incident až po nápravné opatření\", \"udělej z toho celé nápravné opatření\", \"incident a příčina\", \"host si stěžoval, vyřeš to celé\", \"run the incident chain\", \"incident to corrective action\"."
compatibility: "Requires none. Chains incident-writeup and root-cause and reads what they read: the Hospodskej connector when live (wiki, invoices, stock movements, prep tasks, recipes, shifts, sales), otherwise the venue's files, photos and sheets. Hospodskej keeps no temperature log, so readings come from the venue's own records. Never invents a rule, never correlates across clocks it could not align, and nothing reaches a guest without a person sending it."
---

# Incident to corrective action

Chain 2. `incident-writeup` → `root-cause`.

The path from "host našel v guláši plast" to "víme proč, změnili jsme to, a
za týden ověříme, že to drží". Without a chain the two halves drift apart:
the incident is written in the rush of service and the cause is never
looked for, or the cause is "found" the same evening, before anyone has
checked the containers, and the fix goes in against the wrong mechanism.

**Quick start**

→ Safety first; write the incident against a cited rule; five places; history now
→ Gate 1: the responsible person approves the incident
→ Clocks checked, patterns computed, ranked candidate chains, cheapest test
→ Corrective-action plan; effectiveness check empty
→ Gate 2: guest reply reviewed through its redaction diff; a person sends

## Inputs

| Input | Source | Form |
|---|---|---|
| The report | The person in chat, a guest e-mail or review, a staff note | Conversation, text, photo |
| Everything else | What the two members read | See each member |

## The six steps

**1. Safety line and the incident.** Load `../incident-writeup/SKILL.md`
before this step: a chain that works from memory of its members drops their
rules. The incident is captured as stated, cited against the venue's rule at
the version in force (or blocked as `requirement_not_located`), scoped
outward, and every portion is placed across all five places with
containment, guest side first.

**2. History at write time.** Still `incident-writeup`: the search runs now,
not on request, and says whether the earlier fix held. Notifications are
drafted, none sent. The incident's register row is written on the user's
yes, as `awaiting_approval` or `blocked`.

**Gate 1.** The chain pauses and says so: *"Zastaveno u brány 1, po kroku 2:
incident je návrh. Než začnu hledat příčinu, potřebuji, aby odpovědná osoba
potvrdila, co se našlo, pravidlo, rozsah a zadržení. Kdo incident
schvaluje?"* A missing rule is a reason the incident is not ready; fixing it
does not pass the gate, the person's approval does.

**3. Clocks and patterns.** Load `../root-cause/SKILL.md` before this step.
POS, thermometer and shift clocks are checked on one shared event; if they
cannot be aligned, time-based correlation is refused and the output says
which conclusions survive. Clustering and trends are computed against base
rates.

**4. Ranked candidate chains.** For and Against on every link, Confirm and
Kill tests, one cheapest discriminating test. A tie is stated. No chain ends
on a person.

**5. Corrective-action plan.** Containment done, correction, corrective
actions each breaking a named link, owners as roles, verification dates, the
effectiveness check empty on purpose. No action blocks staff. Where the
earlier fix failed, the plan says why.

**6. Guest reply.** When there is a guest, the reply is drafted with its
redaction diff. **Gate 2**: the manager reviews the diff; a person sends.
The register row gains the investigation fields.

## Gates

| Gate | Where | What it protects |
|---|---|---|
| 1 | After step 2 | Nothing is built on an unconfirmed finding: the responsible person approves the finding, the rule, the scope and the containment |
| 2 | After step 6 | Nothing reaches a guest without the redaction diff reviewed: no staff names, no internal costs, the finding not softened, the remedy decided by the manager |

Per `../../shared/approval-gates.md`: the approver's name is asked, never
inferred; a generic "pokračuj" before the draft was seen approves nothing;
the turn that shows a draft does not also write it.

## Resuming

The chain's state lives in files, so a new chat continues where this one
stopped:

- `report-output/records/incident/<venue_id>_<incident_ref>.yaml`: the incident and its
  `approval_state`.
- The register row `<venue_id>_<incident_ref>`: `status`, investigation
  fields.
- `napravna-opatreni-<incident_ref>-v<n>.docx` and
  `odpoved-hostovi-<incident_ref>-v<n>.docx` with the diff and the redaction
  log.

On *"pokračuj v incidentu 2026-0042"*: read the record and the row, name
the gate reached (*"Incident je schválený, plán je hotový, odpověď hostovi
čeká na kontrolu rozdílů."*), and continue from there. Nothing is redone that
a person already approved.

## Output

Per `../../shared/replies.md`: the incident write-up in the venue's template,
the containment table, the history line, the ranked candidates with the
cheapest test, the corrective-action plan, the evidence appendix with its
figures block (`../../shared/computed-figures.md`), the guest reply in its
outbound block with the diff in the internal block. **The chain writes no
register row of its own**: `incident-writeup` writes the row, `root-cause`
adds to it, one row per incident. The register is reported once, at the
end: *"Aktualizováno **<Venue>: Registr incidentů**, <url>."* only when a
publish returned a URL in this run.

## Edge cases and failure modes

- **The rule cannot be located.** Blocks at step 1; containment and history
  still ran. A complete, honest outcome.
- **Nobody can approve tonight.** The chain stops at gate 1 with everything
  saved; containment is not delayed by the gate.
- **Clocks cannot be aligned.** Step 3 refuses time correlation; supplier,
  batch and item clustering still run, labelled.
- **Two candidates tied.** Both presented; the plan's first action is the
  test that separates them.
- **No guest involved** (a cold room found warm at opening). Step 6 has no
  reply; gate 2 does not apply and the chain closes on the plan.
- **The cause points at the supplier.** Continue in
  `incident-to-alternate-supplier`; this chain does not draft price
  requests.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Both members run on files and the conversation; say so once |
| HACCP plan | Blocked at step 1 with what was searched |
| Temperature history | No trend check; stated in the appendix |
| Any history source | `no_searchable_history`, never "first occurrence" |
| Artifact tools | Documents unaffected; register saved as a file with "Registr incidentů nebyl aktualizován" |

## Chain position

**This is Chain 2 itself.** Members: `incident-writeup`, `root-cause`. When
the leading cause is purchased goods and not tied, Chain 5
(`incident-to-alternate-supplier`) takes over from step 4.

## Reference files

| File | Load when |
|---|---|
| `../incident-writeup/SKILL.md` | Before steps 1 and 2 |
| `../root-cause/SKILL.md` | Before steps 3 to 6 |
| `../../shared/contracts/incident.md` | The hand-off, and what blocks root cause |
| `../../shared/contracts/incident-register-record.md` | Whenever the register is written |
| `../../shared/approval-gates.md` | At both gates |
