# Incident register record

One row of the venue's live page **"<Venue>: Registr incidentů"**. A single
run knows one incident; the register needs all of them, so every
`incident-writeup` and `root-cause` run leaves its row behind and the page is
rebuilt from every row. The row is a separate contract so `incident.md` stays
the stable hand-off between two skills: it copies the few incident fields the
register shows and adds the ones only a register needs. **It carries
references and one-line summaries, never documents**, and never a guest's
name, contact or health details, or a staff member's name.

`contract_version: 1`

| | |
|---|---|
| Producers | `incident-writeup` (creates and updates the row; closes it on the user's word), `root-cause` (adds the investigation fields) |
| Consumer | The **Registr incidentů** page (`../command-center.md`), rebuilt from all rows on each write |
| Key | `record_key` = `<venue_id>_<incident_ref>`. A second run on the same incident overwrites its row (rule 9) |

**Each field is written by the skill that knows it at that moment.** A skill
never writes a field it does not know yet: it leaves it null and the page
says "zatím ne". **An update rewrites the whole row**, so a producer reads
the existing row first and carries forward every field it does not own:
`root-cause` never blanks containment or notifications, and a re-run of
`incident-writeup` never blanks the corrective-action fields.

## From the incident (`incident-writeup`)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `record_key` | string | Required | `bistro-u-lipy_2026-0042` |
| `incident_ref` / `ref_provisional` | string / boolean | Required | A provisional ref shows a "číslo zatím nepřiděleno" pill |
| `venue_id` / `venue_name` | string | Required | Rule 7 |
| `incident_type` | enum | Required | As in `incident.md` |
| `title` | string | Required | The incident's title. Condition, not blame |
| `detected_at` | timestamp with zone | Required | Rule 4 |
| `station` | string or null | Degrades | |
| `supplier_id` / `supplier_name_verbatim` | string or null | Degrades | Rule 3. Null when no supplier is involved |
| `requirement_one_line` | string or null | Degrades | Document and locator. Null with `status: blocked` |
| `containment_summary` | string | Required | *"5 z 5 míst; podáno hostům: nezkontrolováno"*. Built from `checked`, never from `qty` alone |
| `places_unchecked` | integer | Required | Count of `checked: false` entries, computed |
| `notifications_pending` | list of strings | Required | Drafted or held, e.g. `["dodavatel: připraveno", "host: DRŽENO, chybí kontakt"]`. Empty list when none |
| `recurrence` | enum | Required | The incident's value, unchanged |
| `prior_incident_refs` | list of strings | Degrades | From `related_records` |
| `previous_fix_held` | boolean or null | Degrades | Null when there is no prior fix or no searchable history. Never shown as held |

## Register state

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `status` | enum | Required | `blocked` (rule not located), `awaiting_approval`, `open`, `closed` |
| `approval_state` | enum | Required | Copied from the incident at write time |
| `approved_by` | string | Required | As given; `not given` otherwise |
| `owner_role` | string or null | Degrades | Who owns the follow-up, as a role. Null reads "nepřiřazeno" |
| `due_date` | date or null | Degrades | The next committed date: a notification deadline from a document, then a corrective-action verification date. Null reads "bez termínu", never overdue |

## Investigation (`root-cause`)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `root_cause_ref` | string or null | Degrades | Pointer to the corrective-action plan document |
| `leading_cause` | string or null | Degrades | One line, always prefixed "Kandidát:". Never stated as established |
| `cause_tied` | boolean or null | Degrades | True when the top two candidates are tied |
| `corrective_action_summary` | string or null | Degrades | One line per action, max three |
| `corrective_action_owner_role` | string or null | Degrades | A role |
| `verification_due` | date or null | Degrades | Only when a date was committed |
| `effectiveness_check` | string or null | Degrades | **Empty on purpose until the check has happened.** Filled only with what was observed and when |
| `supplier_caused` | boolean or null | Degrades | True only when an approved supplier-caused flag exists; null until investigated |

## Close and provenance

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `closed_at` | timestamp with zone or null | Required when `closed` | When the user said to close it |
| `closed_by` | string or null | Required when `closed` | As the user gave it, asked, never inferred |
| `closed_without_effectiveness_check` | boolean | Required when `closed` | True when closed while `effectiveness_check` was empty. Shown, not blocked |
| `first_recorded_at` | timestamp with zone | Required | Kept from the first write; the oldest is the date in the banner |
| `last_written_by` | string | Required | `incident-writeup` or `root-cause` |
| `last_written_at` | timestamp with zone | Required | |

## How the page reads the rows

| Situation | What the page shows |
|---|---|
| `status: awaiting_approval` | Counted under "čeká na schválení", not under open |
| `status: blocked` | With the open items, pill "blokováno: pravidlo nenalezeno" |
| `places_unchecked` above 0 | Sorted to the top, pill "N míst nezkontrolováno" |
| `previous_fix_held: false` | Pill "opatření nedrželo" |
| `owner_role` null | "nepřiřazeno"; never filled in by the page |
| Investigation fields null | "příčina zatím nehledána" |
| `closed` | Out of every open count, in a collapsed closed section |

Banner, always: *"Eviduje incidenty zapsané přes tento plugin od <datum
nejstaršího first_recorded_at>. Není to celá HACCP evidence podniku."*

## Worked example

`2026-0042` after `incident-writeup` and `root-cause`:

```yaml
contract_version: 1
record_key: bistro-u-lipy_2026-0042
incident_ref: "2026-0042"
ref_provisional: false
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
incident_type: delivery_accepted_out_of_spec
title: "Kuřecí prsa z dodávky převzata při 9,4 °C"
detected_at: 2026-12-18T10:40:00+01:00
station: "kuchyně, příjem"
supplier_id: drubez-vzorova
supplier_name_verbatim: "Drůbež Vzorová s.r.o."
requirement_one_line: "HACCP-plan-U-Lipy-v3.pdf, s. 7, KB 1 Příjem zboží (v3, od 1. 3. 2026)"
containment_summary: "5 z 5 míst zkontrolováno; 10 kg odděleno v boxu 2"
places_unchecked: 0
notifications_pending: ["dodavatel: reklamace připravena"]
recurrence: recurrence_prior_fix_failed
prior_incident_refs: ["2026-0031"]
previous_fix_held: false

status: open
approval_state: approved
approved_by: "Jana Malá, provozní"
owner_role: "provozní"
due_date: 2026-12-27

root_cause_ref: "napravna-opatreni-2026-0042-v1.docx"
leading_cause: "Kandidát: dodávka přijela teplá (přerušený chladicí řetězec u dodavatele), na příjmu se neměřilo"
cause_tied: false
corrective_action_summary: "Měření při příjmu jako úkol v checklistu Příjem s připomínkou na kiosku; reklamace a jednání s dodavatelem; poptávka alternativního dodavatele"
corrective_action_owner_role: "provozní"
verification_due: 2026-12-27
effectiveness_check: null
supplier_caused: true

closed_at: null
closed_by: null
closed_without_effectiveness_check: false
first_recorded_at: 2026-12-18T11:40:00+01:00
last_written_by: root-cause
last_written_at: 2026-12-19T09:15:00+01:00
```

Note `effectiveness_check: null` with a verification date set: the check is
planned, not done. Writing "opatření funguje" before 27. 12. would be a false
record.
