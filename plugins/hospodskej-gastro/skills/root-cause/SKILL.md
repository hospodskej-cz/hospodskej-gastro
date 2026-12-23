---
name: root-cause
description: "Finds why a food-safety or quality incident happened in a restaurant, café or bar. Checks that the POS, thermometer and shift clocks agree before correlating, runs the pattern checks in code (clustering by shift, station, supplier, delivery, item, weekday and time of day against the base rate; the temperature trend before an excursion; a repair, outage or menu change), and ranks candidate causal chains with evidence for and against each link and the cheapest separating test. Never gives one unqualified verdict and never stops at a person. Drafts the corrective-action plan with owners as roles and verification dates, the effectiveness check left empty; raises the supplier-caused flag only when the leading candidate is purchased goods and not tied; puts any guest reply behind a redaction diff. Use when someone says \"proč se to stalo\", \"najdi příčinu\", \"nápravné opatření\", \"ať se to neopakuje\", \"odpověz hostovi na stížnost\", \"je to chyba dodavatele?\", \"root cause\", \"corrective action plan\"."
compatibility: "Requires none. Reads the incident record from incident-writeup. With the Hospodskej connector live it reads list_shifts and get_employee_attendance (shift times as a clock and a base rate, never to blame a person), list_invoices and get_invoice (deliveries), list_stock_movements, analyze_write_offs and list_prep_tasks (batches and prep), list_recipes and get_recipe (menu changes, allergens), list_tasks and get_task, search_wiki and get_wiki_article, and get_revenue (sales as a denominator). Temperature trends come from the venue's own logger exports or sheets, because Hospodskej keeps no temperature log. Without the connector it runs on the incident and the venue's files; a check without data is reported as could not run."
---

# Root cause and corrective action

Three rules carry it:

- **Compute, do not eyeball** a cluster, a base rate or a temperature trend.
- **Rank, do not conclude.** A confident wrong cause ends the investigation
  and the problem returns.
- **An investigation that ends on a person has stopped one question early.**
  "Kuchař nezměřil teplotu" is a symptom; "na příjmu v 10:00 je jeden člověk
  a měření nikde nepřipomíná" is a cause a change can remove.

**Quick start**

→ Approved incident; clocks checked, then patterns in code against base rates
→ Ranked candidate chains; one cheapest discriminating test
→ Corrective-action plan; effectiveness check empty
→ Supplier-caused flag only when leading and not tied; a named person approves
→ Guest reply behind a redaction diff; nothing sent; register row updated

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): stations, shift pattern, the business-day boundary, the logger and
its clock if known, the register URL.

| Input | Source |
|---|---|
| The incident | `incident-writeup`: `../../shared/contracts/incident.md` |
| Temperature history | Logger export, temperature sheets, photos of displays |
| Shift times | `list_shifts`, `get_employee_attendance`; the shift plan |
| Deliveries | `list_invoices`, `get_invoice`; delivery notes |
| Prep and batches | `list_prep_tasks`, `list_stock_movements`, labels |
| Sales (denominators, timing) | `get_revenue`, POS bill export |
| Repairs and outages | Outage records (`../../shared/contracts/outage-record.md`), service invoices and book |
| Menu changes | `list_recipes`, `get_recipe`, the user's word |
| Prior incidents and fixes | The register, the incident's `related_records` |

**Carry the incident's open questions forward; never close them by
omission.** An unchecked place stays unchecked, a minimum scope stays "nejméně",
`no_searchable_history` stays exactly that.

## Workflow

### Step 1 — Load the incident and check the gates

**The corrective-action plan, the guest reply and the supplier flag need an
approved incident with a located rule.** If `approval_state` is not
`approved`, or `requirement_not_located` is true, say which, and run Steps 2
to 4 as a draft labelled *"návrh, incident zatím neschválen"*.

### Step 2 — Check the clocks before correlating

Confirm the offset on one event visible in two sources. **Cannot verify →
refuse to correlate**, and say which conclusions survive. Load
`reference/pattern-checks.md`.

### Step 3 — Run the pattern checks, in code

Clustering, the temperature trend before an excursion, correlation with an
event (only after Step 2 verified the clocks) and recurrence, per the same
reference. Every figure goes into the figures block
(`../../shared/computed-figures.md`), and **a cluster is described by shift or
station, never by a name**.

### Step 4 — Rank candidate causal chains

**Each candidate is a chain, not a label**, and every link carries its own For
and Against lines citing the source. A link with nothing under For is named the
weak point of that chain. Each candidate has a **Confirm** test and a **Kill**
test on separate lines; after the ranking, one line: **"Nejlevnější rozlišující
test:"**, the single check that settles the most for the least, and which
candidates it separates. **A tie is stated as a tie** with the test that would
break it, never broken to look cleaner. Load
`reference/candidates-and-actions.md`.

### Step 5 — Draft the corrective-action plan

One table: containment done, correction, corrective action (each names the
link it breaks), owner as a role, verification date, and the **effectiveness
check left empty on purpose** until it has happened. **Every action must work
without blocking staff.** Where the earlier fix failed, the plan says **why it
did not hold** and does not propose the same thing again.

### Step 6 — Route the supplier signal

**Raise the supplier-caused flag only when the leading candidate runs through
purchased goods and is not tied.** A tie holds the flag and names the test. It
always carries `evidence_against` and `competing_candidates`, is stamped
`cause_determined_at` when raised, and waits for a named person: *"Kdo
potvrzuje, že příčinou je dodavatel?"* Say in one line: *"cause_determined_at
je prostřední ze tří časů řetězce 5; zpětně ho doplnit nejde."* Per
`../../shared/contracts/supplier-caused-flag.md`.

### Step 7 — Guest reply behind a redaction diff

When the incident has a guest, the reply is drafted from the investigation
and **the diff between the internal findings and the reply is what the
manager approves**. Load `reference/guest-reply-redaction.md`.

### Step 8 — Update the register row

After the user's yes to the plan, never in the turn that first shows it: read
the row keyed `<venue_id>_<incident_ref>`, **carry forward every field
`incident-writeup` owns**, and add the investigation fields per
`../../shared/contracts/incident-register-record.md` and
`../../shared/command-center.md`: `leading_cause` prefixed *"Kandidát:"*,
`effectiveness_check` null, `supplier_caused` only with an approved flag.

## Approval gates

Per `../../shared/approval-gates.md`: the **approved incident** (Step 1), the
**supplier-caused determination** (Step 6) and the reviewed **redaction diff**
(Step 7). Nothing is written to Hospodskej or any system.

## Output

Per `../../shared/replies.md`: the freshness line; ranked candidates with their
tests; the corrective-action plan in full, saved as
`napravna-opatreni-2026-0042-v1.docx`; the evidence appendix (timeline with
clock check, all checks in their three states, every source); the figures
block; the flag, when raised, saved as
`report-output/records/supplier-caused-flag/<venue_id>_<incident_ref>.yaml`;
the guest reply in its outbound block with the diff in the internal block.

## Edge cases and failure modes

- **The logger export stops before the excursion.** Say so; never reason
  from the adjacent hours as if they were the event.
- **Clustering points at one person's shifts.** Report the shift pattern
  (*"soustředí se do ranních příjmů v úterý a čtvrtek"*) and recommend the
  manager looks in person; the chain continues to the system cause.
- **One thermometer for everything, never checked.** Measurement itself
  becomes a candidate; the cheapest test is an ice-water check today.
- **Asked to drop the recurrence or blame the supplier outright.** Refused,
  recorded in the redaction log, ranking unchanged.

## Degradation

| Not available | What happens |
|---|---|
| Temperature history | No trend check; reasons from the readings in the incident and says so |
| Shift data | No shift clustering; says so |
| Sales data | No base rates for items and covers; raw counts shown as counts only |
| Artifact tools | Register saved as a file, "Registr incidentů nebyl aktualizován" |

## Chain position

Step 2 of **Chain 2, incident-to-corrective-action**, and of **Chain 5,
incident-to-alternate-supplier**, where it emits the flag for
`supplier-sourcing`.

## Reference files

| File | Load when |
|---|---|
| `reference/pattern-checks.md` | Steps 2 and 3, always |
| `reference/candidates-and-actions.md` | Steps 4 and 5 |
| `reference/guest-reply-redaction.md` | Step 7, whenever a guest is involved |
