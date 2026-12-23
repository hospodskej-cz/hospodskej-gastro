---
name: incident-writeup
description: "Writes up a food-safety or quality incident in a restaurant, café or bar: what was found exactly as reported (time with zone, who reported it, the measured temperature and with which thermometer), the rule it breaks cited from the venue's own HACCP plan, SOP or wiki article at the version in force, which portions and batches are suspect and where every one of them is across five places, and the containment for each. Searches history at the moment of writing and says whether the earlier fix held. Never invents a rule: one it cannot locate blocks the write-up as requirement_not_located. Drafts what a guest, the supplier or the authority may need to be told and sends nothing, never names a staff member as at fault, and keeps the venue's Registr incidentů current. Use when someone says \"zapiš incident\", \"host si stěžuje\", \"host našel v jídle sklo\", \"lednice měla ráno 9 °C\", \"vrátili jsme dodávku\", \"uzavři incident 2026-0042\", \"write up this incident\", \"a guest got sick after dinner\"."
compatibility: "Requires none. With the Hospodskej connector live it reads search_wiki and get_wiki_article (HACCP plan and SOPs in the wiki), list_invoices, get_invoice and list_suppliers (deliveries), list_prep_tasks, list_expiring_stock, list_stock_movements and analyze_write_offs (batches, expiry, write-off notes), get_recipe (allergens 1-14), list_tasks and get_task (problems staff reported) and get_revenue (what was sold). Hospodskej keeps no temperature log or HACCP record, so readings come from the venue's own sheets, logger exports and photos. Without the connector it runs on the report, photographed sheets and labels, delivery notes, a POS export and the HACCP plan as a file."
---

# Incident write-up

Five questions in order, each resting on the one before: what was found,
against which rule, how much is suspect, where all of it is now, and whether
it happened before and the last fix held. **Safety comes before the record.**

**Quick start**

→ Safety line first; then capture, rule or block, scope, five places, history
→ Draft guest, supplier, authority notices; send none
→ Show the write-up; on a yes, write the register row

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): where the HACCP plan lives, the incident template, stations,
suppliers, who is responsible for food safety, and the register URL under
`## Dashboards`. Check for an existing register row.

| Input | Source |
|---|---|
| The report | Chat, a guest e-mail, a review, a staff note |
| Readings | Temperature sheet, logger export, probe, display photo |
| The rule | HACCP plan, SOP, sanitační řád; `search_wiki`, `get_wiki_article` |
| Deliveries | `list_invoices`, `get_invoice`, `list_suppliers`; the delivery note |
| Batches, prep, expiry | `list_prep_tasks`, `list_expiring_stock`, `list_stock_movements`, labels |
| Allergens | `get_recipe` (codes 1-14 from ingredients) |
| Sold in the window | `get_revenue`, POS bill export |
| Prior incidents | The register, the venue's book, `list_tasks` (include done), `get_task`, `analyze_write_offs` notes |

**What Hospodskej does not hold.** No temperature log: a done task "Změřit
teploty v lednicích" proves a tick, not a reading. Its cases and Google reviews
are not in the connector: ask for them pasted, else say they were not searched.

## Workflow

### Step 1 — Safety line, then the report as stated

**If a guest, staff or food may be at risk right now, the instruction comes
first**: *"Má-li host potíže s dýcháním, otok rtů nebo jazyka, vyrážku po
celém těle nebo kolabuje, volejte 155 a řiďte se pokyny dispečera. Zápis
počká."* For a cold room: *"Z boxu zatím nic nevydávejte, dveře držte
zavřené, zboží přesuňte do funkční lednice a zapište čas přesunu."*

Then capture **what was found as stated**: the time with its zone, the words
kept (*"kolem půl desáté"*) beside the time used; who reported it, as a role;
the reading with **which instrument**, **where** (core, air, surface) and when
that thermometer was last checked. A display shows air, perhaps mid-defrost; an
infrared gun shows the pack's surface: neither is upgraded to a core
temperature. A smell or a look is captured as subjective.

### Step 2 — Cite the rule

**Cite the document, the place in it and the version in force on the day.** The
limit is the venue's number from its plan, never one from memory. Search the
setup's HACCP plan, then `search_wiki` ("HACCP", "příjem", "teploty",
"alergeny", the item), then SOP files. **Cannot locate it →
`requirement_not_located`, status `blocked`, with what was searched.**
Containment and history still run; approval waits for the rule. *"Blokace je
normální výsledek: lepší otázka než vymyšlený limit."* Load
`reference/requirement-citation.md`.

### Step 3 — Scope the suspect quantity

**Reason from the suspected mechanism outward, and state the assumption.**
**Incomplete traceability widens the scope** and says why; a number that is
only what could be counted prints as "nejméně". Load
`reference/scope-and-containment.md`.

### Step 4 — Five places, and containment for each

**All five places, including with zero, guest side first.** The table cell
comes from `checked`: *"0 (zkontrolováno)"* or *"nezkontrolováno"*, never one
for the other.

Containment holds food, not people. A change in Hospodskej is handed over
exactly: *"V aplikaci zapište odpis položky Kuřecí prsa, 4,2 kg, s poznámkou
„incident 2026-0042"."*

### Step 5 — Search history now

**The search runs when the incident is written**: every source of prior
incidents above, movement notes (*"teplé", "zkažené"*), the same supplier's
invoices, pasted complaints. Match on type, item, supplier, station and
storage unit; record each query with its window and count.

**Say whether the earlier fix held**: *"Stejný dodavatel dodal teplé kuře už
11. 12. (incident 2026-0031). Tehdy dohodnuté „měřit při příjmu, nad limit
    nepřevzít" dnes neproběhlo: opatření nedrželo."* No searchable source is
    `no_searchable_history`, never a first occurrence; earlier incidents with no
    recorded fix are `recurrence_fix_unknown`.

### Step 6 — Draft the notifications

Assess guest, supplier and authority separately; draft what is needed or
worth considering; send none. Load `reference/notifications.md`.

### Step 7 — Show it, then write the register row

Print the write-up in full. **The turn that shows the draft does not write the
register**; it ends with *"Mám incident zapsat do Registru incidentů jako
čekající na schválení?"* On a yes, read the row keyed
`<venue_id>_<incident_ref>`, carry forward what `root-cause` wrote, write it
per `../../shared/contracts/incident-register-record.md` and publish
**"<Venue>: Registr incidentů"** per `../../shared/command-center.md`. Without
a returned URL save `registr-incidentu-<venue_id>.html` and say *"Registr
incidentů nebyl aktualizován: <důvod>."*

### Closing an incident

**Closing is the user's decision.** On *"uzavři incident 2026-0042"*: read
the row, ask *"Koho mám uvést jako toho, kdo incident uzavřel?"*, and if the
effectiveness check is empty say once *"Uzavíráte bez ověření účinnosti;
zapíšu to tak."* without blocking. Set `closed` with `closed_at`, `closed_by`,
republish. A failed write is *"Incident 2026-0042 nebyl v registru uzavřen:
<důvod>."*; an incident with no row is not in the register and is not closed.

## Approval gates

Per `../../shared/approval-gates.md`. **The incident is final only when the
responsible person approves** the finding, the rule, the scope and the
containment: ask *"Kdo incident schvaluje?"*. Until then `root-cause` drafts
no corrective-action plan, guest reply or supplier flag (gate 1 of Chains 2
and 5). No containment step stops a shift or a closing.

## Output

Per `../../shared/replies.md`: safety lines; the freshness line (*"Teplotní
list do 18. 12. 22:00, faktury do 17. 12.; teplotní záznamy v Hospodskej
nejsou."*); **the write-up in full** in the venue's template when given,
saved as `incident-2026-0042.docx`; the five-row containment table sorted by
urgency; the history line; notices in outbound blocks; a figures block
(`../../shared/computed-figures.md`); decisions waiting. The record goes to
`report-output/records/incident/<venue_id>_<incident_ref>.yaml`
(`../../shared/contracts/incident.md`).

## Edge cases and failure modes

- **"Alergeny nezadány"** on an ingredient in `get_recipe`: the dish cannot
  be called free of the allergen, and the gap is a finding. Cross-contact is
  scoped even when the recipe is clean.
- **One guest ill an hour after lunch.** Record what was eaten, when, the
  symptoms as told; no diagnosis.
- **A thermometer never checked.** The reading stands, labelled; the
  unchecked thermometer is a finding of its own.
- **"Honza zapomněl změřit."** Recorded as the step that did not happen
  (*"příjem proběhl bez měření"*), without the name.
- **Expired stock.** Hospodskej's batch expiry is a shelf-life setting and
  `list_expiring_stock` drops batches already swept to expired; the label is
  the evidence, "spotřebujte do" or "minimální trvanlivost do" verbatim.
- **Asked to drop the earlier incident or soften the finding.** Refused, and
  the request is noted in the record.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Runs on the report, photos, delivery notes and files; says so once |
| Temperature records | The reported reading is the only measurement; says no trend can be shown |
| POS sales for the window | `served_to_guests` stays `checked: false`; asks for the bills |
| Venue template | Neutral structure covering the five questions; says so |

## Chain position

Step 1 of **Chain 2, incident-to-corrective-action**, and of **Chain 5,
incident-to-alternate-supplier**. Hands the incident to `root-cause`.

## Reference files

| File | Load when |
|---|---|
| `reference/requirement-citation.md` | Step 2, always |
| `reference/scope-and-containment.md` | Steps 3 and 4 |
| `reference/notifications.md` | Step 6, and whenever a guest, supplier or authority is mentioned |
