---
name: incident-to-alternate-supplier
description: "Runs the chain from a food-safety or quality incident traced to purchased goods through to price requests to alternative suppliers: writes up the incident and its containment, finds the cause against the delivery rather than the kitchen, and only when the leading candidate is the goods and not tied raises a supplier-caused determination that a named person must approve, then prepares comparable price requests that nothing sends until a person releases them. Keeps three timestamps (detected, cause determined, sourcing started) so investigation time and hand-off time stay separate. Use when someone says \"zase nám přivezli teplé maso, najdi jiného dodavatele\", \"dodavatel nám to kazí, potřebujeme náhradu\", \"je to chyba dodavatele, co dál\", \"incident a nový dodavatel\", \"run the supplier incident chain\", \"source around this supplier\"."
compatibility: "Requires none. Chains incident-writeup, root-cause and supplier-sourcing and reads what they read: with the Hospodskej connector live, invoices, suppliers, stock movements and the wiki; otherwise delivery notes, photos, the HACCP plan and the venue's files. A supplier-caused determination needs a named person before anything acts on it, and nothing reaches any supplier, current or new, until a person releases it."
---

# Incident to alternate supplier

Chain 5. `incident-writeup` → `root-cause` → `supplier-sourcing`.

The cross-area chain: a kitchen finding that starts a purchasing action. In
a venue those live in different heads, the chef's and the owner's, and the
usual result is that the second warm delivery is complained about by phone,
the third is accepted because service starts in twenty minutes, and nobody
has asked another supplier for a price by the time the fourth arrives.

**A supplier-caused determination is a commercial claim.** It says a named
supplier caused a food-safety problem, and it can end a long relationship or
breach an exclusive contract. So it waits for evidence that is not tied and
for a named person.

**Quick start**

→ Incident written, contained, history searched; `detected_at` stamped
→ Inherited gate: the incident is approved
→ Cause found against the goods; flag only if leading and not tied; `cause_determined_at` stamped
→ Gate 1: a named person approves the supplier-caused determination
→ Corrective action recorded; reklamace to the current supplier drafted
→ Price requests from the item spec; `sourcing_started_at` stamped
→ Gate 2: nothing reaches a supplier unreleased

## Inputs

| Input | Source | Form |
|---|---|---|
| The incident report | Staff, a receiving check, a guest | Conversation, photo, delivery note |
| The venue's supplier list and recent invoices | `list_suppliers`, `list_invoices` | Connector, files |
| Everything else | What the three members read | See each member |

## The five steps

**1. The incident.** Load `../incident-writeup/SKILL.md` before this step:
a chain that works from memory of its members drops their rules. Written
against the venue's rule, five places addressed, history searched now
(same supplier, same item), reklamace drafted. `detected_at` is stamped.
**Before step 2 the incident must be approved** (inherited from Chain 2,
gate 1).

**2. The cause, against the goods.** Load `../root-cause/SKILL.md` before
this step. The question is whether failures cluster by delivery, batch or
supplier rather than by shift, station or time of day, against base rates,
with delivery-temperature evidence read for air versus core. **The flag is
raised only when the leading candidate runs through the goods and is not
tied.** A tie stops the chain here with the test that separates the
candidates (often: measure the next delivery at the door). When raised, the
flag is stamped `cause_determined_at` and carries `evidence_against` and
`competing_candidates`.

**Gate 1.** *"Zastaveno u brány 1, po kroku 2: návrh určení, že příčinou je
dodavatel Drůbež Vzorová s.r.o. Je to obchodně vážné tvrzení. Kdo ho
potvrzuje?"*

**3. Corrective action recorded.** Still `root-cause`: the plan, including
what changes at the venue's own receiving, because a warm delivery that was
signed for is also the venue's step that did not hold.

**4. Price requests.** Load `../supplier-sourcing/SKILL.md` before this
step. It checks the flag's approval itself (it does not assume it), checks
whether this is the only supplier of the item, stamps `sourcing_started_at`,
and drafts comparable price requests from the flag's `item_spec`.

**5. Release.** **Gate 2**: the reklamace to the current supplier and every
price request are drafts until a person releases and sends them. The chain
ends at release; the comparison and the buyer's decision continue in
`supplier-sourcing`, and the buyer decides.

## Gates

| Gate | Where | What it protects |
|---|---|---|
| Inherited | Before step 2 | The incident is approved by the responsible person |
| 1 | After step 2 | A supplier is named as the cause only with a named person's approval, on a leading candidate that is not tied |
| 2 | Step 5 | Nothing reaches any supplier, current or new, unreleased |

The flag's `approval_state` is part of its payload, and `supplier-sourcing`
blocks on anything not approved (`../../shared/contracts/supplier-caused-flag.md`).

## Three timestamps, not two

| Stamp | Written by | On |
|---|---|---|
| `detected_at` | `incident-writeup` | The incident |
| `cause_determined_at` | `root-cause`, when the flag is raised | The flag |
| `sourcing_started_at` | `supplier-sourcing`, when the first request is drafted for release | Its own sourcing record |

**The middle one is the one that gets dropped and the only one that cannot
be reconstructed.** The output says so beside it every run: *"cause_determined_at
je prostřední ze tří časů; zpětně ho doplnit nejde."* Without it, a week of
honest investigation and two weeks of nobody asking another supplier
collapse into one number, and the second half, the one this chain shortens,
disappears.

## Resuming

State lives in `report-output/records/incident/<venue_id>_<incident_ref>.yaml`,
`report-output/records/supplier-caused-flag/<venue_id>_<incident_ref>.yaml` (its
`approval_state` and stamps) and `supplier-sourcing`'s own records. On
*"pokračuj s dodavatelem k incidentu 2026-0042"*, read them, name the gate
reached, and continue. Stamps already written are never rewritten.

## Output

Per `../../shared/replies.md`: two audiences, two outputs. **Kitchen and
quality**: the incident, containment, candidates, corrective-action plan,
and the register row (written by the members, never a third time by the
chain). **Purchasing**: the flag summary, the single-supplier warning if
any, the reklamace and the price requests, each in its own outbound block.
The three stamps are printed in one table.

## Edge cases and failure modes

- **Tied candidates.** No flag; the chain stops at step 2 with the
  separating test. A tie is not a lead.
- **Approved but low confidence.** Sourcing proceeds labelled as
  precautionary, not as a response to a proven failure.
- **The only supplier of the item.** Said loudly, before any request: losing
  them without an alternative stops a dish.
- **Exclusive supply contract** (a brewery's draught contract, a coffee
  roaster's machine loan). Asking others may breach it; the owner decides
  before any request is released.
- **The venue's own receiving also failed.** Both are in the plan; the flag
  does not erase the venue's step.

## Degradation

| Not available | What happens |
|---|---|
| Invoices and supplier list | Supplier history and single-supplier check from files or asked; said so |
| Delivery-temperature evidence | A supplier-caused flag usually cannot be reached; say that rather than reach it on weaker grounds |
| `item_spec` | `supplier-sourcing` blocks the requests and asks for it |
| Any history source | `no_searchable_history`, never "first occurrence" |

## Chain position

**This is Chain 5 itself.** Members: `incident-writeup`, `root-cause`,
`supplier-sourcing`. Shares steps 1 to 3 with Chain 2
(`incident-to-corrective-action`).

## Reference files

| File | Load when |
|---|---|
| `../incident-writeup/SKILL.md` | Before step 1 |
| `../root-cause/SKILL.md` | Before steps 2 and 3 |
| `../supplier-sourcing/SKILL.md` | Before steps 4 and 5 |
| `../../shared/contracts/supplier-caused-flag.md` | The cross-area hand-off and its stamps |
| `../../shared/approval-gates.md` | At every gate |
