---
name: root-cause
description: "Finds why a food-safety or quality incident happened in a restaurant, café or bar. Checks that the POS, thermometer and shift clocks agree before correlating, runs the pattern checks in code (clustering by shift, station, supplier, delivery, item, weekday and time of day against the base rate; the temperature trend before an excursion; a repair, outage or menu change), and ranks candidate causal chains with evidence for and against each link and the cheapest separating test. Never gives one unqualified verdict and never stops at a person. Drafts the corrective-action plan with owners as roles and verification dates, the effectiveness check left empty; raises the supplier-caused flag only when the leading candidate is purchased goods and not tied; puts any guest reply behind a redaction diff. Use when someone says \"proč se to stalo\", \"najdi příčinu\", \"nápravné opatření\", \"ať se to neopakuje\", \"odpověz hostovi na stížnost\", \"je to chyba dodavatele?\", \"root cause\", \"corrective action plan\"."
compatibility: "Requires none. Reads the incident record from incident-writeup. With the Hospodskej connector live it reads list_shifts and get_employee_attendance (shift times as a clock and a base rate, never to blame a person), list_invoices and get_invoice (deliveries), list_stock_movements, analyze_write_offs and list_prep_tasks (batches and prep), list_recipes and get_recipe (menu changes, allergens), list_tasks and get_task, search_wiki and get_wiki_article, and get_revenue (sales as a denominator). Temperature trends come from the venue's own logger exports or sheets, because Hospodskej keeps no temperature log. Without the connector it runs on the incident and the venue's files; a check without data is reported as could not run."
---

# Root cause and corrective action

The step between "the chicken arrived warm" and "it will not happen again".
It is slow work because the evidence sits in places nobody reads together:
the POS knows when the dish sold, the logger knows when the cold room
warmed, the shift plan knows who was receiving, the delivery note knows when
the van came, and none of their clocks are guaranteed to agree.

Two rules carry the skill. **Compute, do not eyeball**: a cluster, a base
rate or a temperature trend is calculated in code and then read, because
"pátky jsou nejhorší" said from looking at a table is the first thing a sharp
owner tests. **Rank, do not conclude**: the output is candidate causal
chains with the evidence for and against each link. A confident wrong cause
closes the investigation, the fix goes in against the wrong mechanism, and
the next occurrence is a recurrence after a "fixed" incident.

And one rule from Hospodskej: **an investigation that ends on a person has
stopped one question early.** "Kuchař nezměřil teplotu" is a symptom; "na
příjmu v 10:00 je jeden člověk a měření nikde nepřipomíná" is a cause a
change can remove.

**Quick start**

→ Load the incident; check it is approved and its rule was located
→ Check the clocks (POS, thermometer, shifts); misaligned → no correlation, say what survives
→ Run the pattern checks in code, against base rates; clean and could-not-run checks reported
→ Candidate chains, For and Against per link; Confirm and Kill tests; one cheapest discriminating test
→ Corrective-action plan: containment done, correction, corrective action, owner role, verification date, effectiveness check empty
→ Leading candidate is the goods and not tied → supplier-caused flag, a named person approves
→ Guest reply behind a redaction diff; nothing sent
→ Update the incident's register row

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): stations, shift pattern, the business-day boundary, the logger and
its clock if known, the register URL.

| Input | Source | Form |
|---|---|---|
| The incident | `incident-writeup` | `../../shared/contracts/incident.md` |
| Temperature history | The venue's logger export, temperature sheets, photos of displays | CSV/XLSX, photo |
| Shift times | `list_shifts`, `get_employee_attendance`; the shift plan | Connector, file |
| Deliveries | `list_invoices`, `get_invoice`; delivery notes | Connector, photo |
| Prep and batches | `list_prep_tasks`, `list_stock_movements`, labels | Connector, photo |
| Sales (denominators, timing) | `get_revenue`, POS bill export | Connector, CSV |
| Repairs and outages | `outage-record` files, service invoices, the service book | `../../shared/contracts/outage-record.md`, files |
| Menu changes | `list_recipes`, `get_recipe`, the user's word | Connector, conversation |
| Prior incidents and fixes | The register, the incident's `related_records` | Page, record |

**Carry the incident's open questions forward; never close them by
omission.** An unchecked place stays unchecked in the plan; a minimum scope
stays "nejméně"; `no_searchable_history` stays exactly that.

## Workflow

### Step 1 — Load the incident and check the gates

**The corrective-action plan, the guest reply and the supplier flag need an
approved incident with a located rule.** If `approval_state` is not
`approved`, or `requirement_not_located` is true, say which, and run Steps 2
to 4 as a draft labelled *"návrh, incident zatím neschválen"*. Evidence
gathering does not wait; decisions built on an unapproved finding do.

### Step 2 — Check the clocks before correlating

**Different sources keep different time.** The POS and Hospodskej run in
Prague time; a cheap data logger may run in UTC, or never switched to winter
time; a delivery note's time is handwritten; a kiosk clock-in is when
someone pressed the button. Confirm the offset on one event visible in two
sources: the door-open spike against the delivery note, the last bill
against the closing.

**Cannot verify → refuse to correlate**, and say which conclusions survive:
clustering by supplier, delivery or batch does not need clocks. Load
`reference/pattern-checks.md`.

### Step 3 — Run the pattern checks, in code

- **Clustering** by shift, station, supplier, delivery, item, weekday and
  time of day, each against its base rate: five complaints on Friday evening
  mean little if Friday evening sells a third of the week's covers.
- **Temperature trend** before an excursion: a steady climb, a step, a
  sawtooth of door openings, or a defrost cycle that is normal. A gap in the
  log is missing data, not a cold room in range.
- **Correlation** with a repair, an outage, a menu change or a supplier
  switch, only after Step 2 verified the clocks.
- **Recurrence**, read forward from the incident and weighted heavily.

Small numbers stay small (*"3 stížnosti, z toho 2 v pátek: to není vzorec"*).
Checks that found nothing and checks that could not run are reported
separately in the appendix. Every figure comes from the computation into the
figures block (`../../shared/computed-figures.md`), and **a cluster is
described by shift or station, never by a name**.

### Step 4 — Rank candidate causal chains

**Each candidate is a chain, not a label**, and every link carries its own
For and Against lines citing the source. A link with nothing under For is
named the weak point of that chain. Each candidate has a **Confirm** test and
a **Kill** test on separate lines; after the ranking, one line: **"Nejlevnější
rozlišující test:"**, the single check that settles the most for the least,
and which candidates it separates. **A tie is stated as a tie** with the test
that would break it. Load `reference/candidates-and-actions.md`.

### Step 5 — Draft the corrective-action plan

One table: **containment done** (from the incident), **correction** (put
this occurrence right), **corrective action** (remove the cause; each names
the link it breaks), **owner as a role**, **verification date**, and the
**effectiveness check left empty on purpose** until it has happened. An
action that breaks no link is labelled *"zlepšení, ne nápravné opatření"*.

**Every action must work without blocking staff.** "Kuchař nesmí převzít
dodávku bez podpisu vedoucího" becomes *"úkol Změřit teplotu při příjmu v
checklistu Příjem, připomínka na kiosku při závozu, kontrola listu
manažerem jednou týdně"*, handed over for the manager to set up in the
Hospodskej app. Where the earlier fix failed, the plan says **why it did not
hold** and does not propose the same thing again.

### Step 6 — Route the supplier signal

**Raise the supplier-caused flag only when the leading candidate runs
through purchased goods and is not tied.** A tie holds the flag and names
the test. The flag carries `evidence_against` and `competing_candidates`
always, is stamped `cause_determined_at` when raised, and does nothing until
a named person approves: *"Kdo potvrzuje, že příčinou je dodavatel?"* Say in
one line: *"cause_determined_at je prostřední ze tří časů řetězce 5; zpětně
ho doplnit nejde."* Per `../../shared/contracts/supplier-caused-flag.md`.

### Step 7 — Guest reply behind a redaction diff

When the incident has a guest, the reply is drafted from the investigation
and **the diff between the internal findings and the reply is what the
manager approves**: no staff names, no internal costs, the finding not
softened, apology and remedy proposed for the manager to decide. Every
removal request is recorded, including refused ones. Load
`reference/guest-reply-redaction.md`.

### Step 8 — Update the register row

Read the row keyed `<venue_id>_<incident_ref>`, **carry forward every field
`incident-writeup` owns**, add `leading_cause` prefixed *"Kandidát:"*, the
corrective-action summary, owner role, verification date,
`effectiveness_check: null`, and `supplier_caused` only when an approved flag
exists. Per `../../shared/contracts/incident-register-record.md` and
`../../shared/command-center.md`; the write follows the user's yes to the
plan, never the turn that first shows it.

## Approval gates

Per `../../shared/approval-gates.md`:

- **Incident approved** before the plan, the reply or the flag (Step 1).
- **Supplier-caused determination**: a named person, asked, never inferred.
- **Guest reply**: the redaction diff is reviewed; a person sends.
- **Nothing written** to Hospodskej or any system; checklist tasks and
  reminders are handed over for the manager to create.

## Output

Per `../../shared/replies.md`: the freshness line; ranked candidates with For
and Against per link, Confirm and Kill tests and the cheapest discriminating
test; the corrective-action plan in full, saved as
`napravna-opatreni-2026-0042-v1.docx`; the evidence appendix (timeline with
clock check and residual uncertainty, checks found, clean and could not run,
every source); the figures block; the flag saved as
`report-output/records/supplier-caused-flag/<venue_id>_<incident_ref>.yaml` when raised;
the guest reply in `=== ODPOVĚĎ HOSTOVI — K ODESLÁNÍ ===` with its diff in
the internal block; the register line, *"Aktualizováno …"* only when a URL
came back.

## Edge cases and failure modes

- **The logger export stops before the excursion.** Say so; never reason
  from the adjacent hours as if they were the event.
- **High readings every six hours.** Likely defrost; check the unit's
  defrost schedule before calling it an excursion, and say air is not core.
- **Clustering points at one person's shifts.** Report the shift pattern
  (*"soustředí se do ranních příjmů v úterý a čtvrtek"*) and recommend the
  manager looks in person; the chain continues to the system cause.
- **The kitchen is sure "u nás to nebylo".** That is a candidate with its
  evidence, not a conclusion; it is ranked like the others.
- **A menu change coincides.** Coincidence is a candidate link, not proof;
  name the test.
- **One thermometer for everything, never checked.** Measurement itself
  becomes a candidate; the cheapest test is an ice-water check today.
- **Asked to drop the recurrence or blame the supplier outright.** Refused,
  recorded in the redaction log, ranking unchanged.

## Degradation

| Not available | What happens |
|---|---|
| Temperature history | No trend check; reasons from the readings in the incident and says so |
| Verified clock alignment | Correlation refused; clustering by supplier, delivery and batch still runs, labelled |
| Shift data | No shift clustering; says so; no names are ever needed for the others |
| Sales data | Base rates for items and covers cannot be computed; raw counts shown as counts only |
| Prior incidents | `no_searchable_history`, never a first occurrence |
| Approved incident | Draft candidates and appendix only; no plan, reply or flag |
| Artifact tools | Plan unaffected; register saved as a file, "Registr incidentů nebyl aktualizován" |

## Chain position

**Chain 2, incident-to-corrective-action**, step 2: closes on the plan and
the reviewed guest reply. **Chain 5, incident-to-alternate-supplier**, step
2: emits the supplier-caused flag for `supplier-sourcing` and stamps the
middle timestamp. Adds the investigation fields to the incident's register
row.

## Reference files

| File | Load when |
|---|---|
| `reference/pattern-checks.md` | Steps 2 and 3, always |
| `reference/candidates-and-actions.md` | Steps 4 and 5 |
| `reference/guest-reply-redaction.md` | Step 7, whenever a guest is involved |
| `../../shared/contracts/incident.md` | Step 1 |
| `../../shared/contracts/supplier-caused-flag.md` | Step 6 |
| `../../shared/contracts/incident-register-record.md` | Step 8 |
| `../../shared/computed-figures.md` | Step 3 and before any number |
