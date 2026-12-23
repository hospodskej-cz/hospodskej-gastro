---
name: incident-to-alternate-supplier
description: "Runs the chain from a food-safety or quality incident traced to purchased goods through to price requests to alternative suppliers: writes up the incident and its containment, finds the cause against the delivery rather than the kitchen, and only when the leading candidate is the goods and not tied raises a supplier-caused determination that a named person must approve, then prepares comparable price requests that nothing sends until a person releases them. Keeps three timestamps (detected, cause determined, sourcing started) so investigation time and hand-off time stay separate. Use when someone says \"zase nám přivezli teplé maso, najdi jiného dodavatele\", \"dodavatel nám to kazí, potřebujeme náhradu\", \"je to chyba dodavatele, co dál\", \"incident a nový dodavatel\", \"run the supplier incident chain\", \"source around this supplier\"."
compatibility: "Requires none. Chains incident-writeup, root-cause and supplier-sourcing and reads what they read: with the Hospodskej connector live, invoices, suppliers, stock movements and the wiki; otherwise delivery notes, photos, the HACCP plan and the venue's files. A supplier-caused determination needs a named person before anything acts on it, and nothing reaches any supplier, current or new, until a person releases it."
---

# Incident to alternate supplier

Chain 5. `incident-writeup` → `root-cause` → `supplier-sourcing`. Load each
member before its steps: a chain that works from memory of its members drops
their rules.

**A supplier-caused determination is a commercial claim**: it can end a long
relationship or breach an exclusive contract, so it waits for evidence that is
not tied and for a named person.

**Quick start**

→ Incident written, contained and approved
→ Cause found against the goods; flag only if leading and not tied
→ Gate 1: a named person approves the supplier-caused determination
→ Reklamace and price requests drafted; Gate 2: nothing sent unreleased

## Inputs

The incident report, `list_suppliers` and `list_invoices` or their files, and
what the three members read.

## The five steps

**1. The incident.** Load `../incident-writeup/SKILL.md`. History is searched
for the same supplier and item; the reklamace is drafted.

**2. The cause, against the goods.** Load `../root-cause/SKILL.md`. Do
failures cluster by delivery, batch or supplier rather than by shift, station
or time of day, against base rates, with delivery temperatures read for air
versus core? **The flag is raised only when the leading candidate runs through
the goods and is not tied.** A tie stops the chain here with the test that
separates the candidates (often: measure the next delivery at the door).

**Gate 1.** *"Zastaveno u brány 1, po kroku 2: návrh určení, že příčinou je
dodavatel Drůbež Vzorová s.r.o. Je to obchodně vážné tvrzení. Kdo ho
potvrzuje?"*

**3. Corrective action recorded.** Still `root-cause`: the plan includes what
changes at the venue's own receiving, because a warm delivery that was signed
for is also the venue's step that did not hold.

**4. Price requests.** Load `../supplier-sourcing/SKILL.md`. It checks the
flag's approval itself, checks whether this is the only supplier of the item,
and drafts comparable price requests from the flag's `item_spec`.

**5. Release** through **Gate 2**. The comparison continues in
`supplier-sourcing`, and the buyer decides.

## Gates

| Gate | Where | What it protects |
|---|---|---|
| Inherited from Chain 2 | Before step 2 | The incident is approved by the responsible person |
| 1 | After step 2 | A supplier is named as the cause only with a named person's approval, on a leading candidate that is not tied |
| 2 | Step 5 | The reklamace and every price request stay drafts until a person releases and sends them |

## Three timestamps, not two

`detected_at` on the incident, `cause_determined_at` on the flag when it is
raised, `sourcing_started_at` on `supplier-sourcing`'s own record when the
first request is drafted for release. All three are printed in one table every
run, and beside the middle one: *"cause_determined_at je prostřední ze tří
časů; zpětně ho doplnit nejde."*

## Resuming

State lives in `report-output/records/incident/<venue_id>_<incident_ref>.yaml`,
`report-output/records/supplier-caused-flag/<venue_id>_<incident_ref>.yaml` and
`supplier-sourcing`'s own records. On *"pokračuj s dodavatelem k incidentu
2026-0042"*, read them, name the gate reached, and continue. Stamps already
written are never rewritten.

## Output

Per `../../shared/replies.md`, for two audiences. **Kitchen and quality**: the
incident, candidates, corrective-action plan and the register row (written by
the members, never by the chain). **Purchasing**: the flag summary, any
single-supplier warning, the reklamace and the price requests, each in its own
outbound block.

## Edge cases and failure modes

- **The only supplier of the item.** Said loudly, before any request: losing
  them without an alternative stops a dish.
- **Exclusive supply contract** (a brewery's draught contract, a coffee
  roaster's machine loan). Asking others may breach it; the owner decides
  before any request is released.

## Degradation

| Not available | What happens |
|---|---|
| Invoices and supplier list | Supplier history and single-supplier check from files or asked; said so |
| Delivery-temperature evidence | A supplier-caused flag usually cannot be reached; say that rather than reach it on weaker grounds |

## Chain position

**This is Chain 5 itself.** Shares steps 1 to 3 with Chain 2
(`incident-to-corrective-action`).

## Reference files

The three members' `SKILL.md`, at the steps named above;
`../../shared/contracts/supplier-caused-flag.md` for the hand-off, its blocks
and its stamps; `../../shared/approval-gates.md` at every gate.
