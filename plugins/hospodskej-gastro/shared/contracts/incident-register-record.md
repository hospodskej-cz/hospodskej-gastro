# Incident register record

One row of the venue's live page **"<Venue>: Registr incidentů"**. **It
carries references and one-line summaries, never documents**, and never a
guest's name, contact or health details, or a staff member's name.

| | |
|---|---|
| Producers | `incident-writeup` (creates, updates and, on the user's word, closes the row), `root-cause` (investigation fields) |
| Consumer | That page (`../command-center.md`), rebuilt from all rows on each write |
| Key | `record_key` = `<venue_id>_<incident_ref>`. A re-run overwrites its row |

A field not yet known stays null and the page says "zatím ne". **An update
rewrites the whole row**, so a producer reads the existing row first and
carries forward every field it does not own: `root-cause` never blanks
containment or notifications, `incident-writeup` never blanks the
investigation fields.

## From the incident (`incident-writeup`)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `record_key` | string | Required | The key above |
| `incident_ref` / `ref_provisional` | string / boolean | Required | Provisional: pill "číslo zatím nepřiděleno" |
| `venue_id` / `venue_name` | string | Required | |
| `incident_type` | enum | Required | As in `incident.md` |
| `title` | string | Required | Condition, not blame |
| `detected_at` | timestamp with zone | Required | |
| `station` | string or null | Degrades | |
| `supplier_id` / `supplier_name_verbatim` | string or null | Degrades | |
| `requirement_one_line` | string or null | Degrades | Document and locator. Null with `status: blocked` |
| `containment_summary` | string | Required | *"5 z 5 míst; podáno hostům: nezkontrolováno"*. Built from `checked`, never from `qty` alone |
| `places_unchecked` | integer | Required | Computed count of `checked: false` |
| `notifications_pending` | list of strings | Required | Drafted or held, e.g. `["host: DRŽENO, chybí kontakt"]`. Empty list when none |
| `recurrence` | enum | Required | The incident's value, unchanged |
| `prior_incident_refs` | list of strings | Degrades | From `related_records` |
| `previous_fix_held` | boolean or null | Degrades | Null without a prior fix or searchable history; never shown as held |

## Register state

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `status` | enum | Required | `blocked` (rule not located), `awaiting_approval`, `open`, `closed` |
| `approval_state` | enum | Required | Copied from the incident |
| `approved_by` | string | Required | As given, else `not given` |
| `owner_role` | string or null | Degrades | Who owns the follow-up, as a role |
| `due_date` | date or null | Degrades | The next committed date: a notification deadline from a document, then a verification date. Null reads "bez termínu", never overdue |

## Investigation (`root-cause`)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `root_cause_ref` | string or null | Degrades | The corrective-action plan document |
| `leading_cause` | string or null | Degrades | One line, prefixed "Kandidát:", never as established |
| `cause_tied` | boolean or null | Degrades | Top two candidates tied |
| `corrective_action_summary` | string or null | Degrades | One line per action, max three |
| `corrective_action_owner_role` | string or null | Degrades | A role |
| `verification_due` | date or null | Degrades | Only a committed date |
| `effectiveness_check` | string or null | Degrades | **Empty on purpose until the check has happened.** Filled only with what was observed and when |
| `supplier_caused` | boolean or null | Degrades | True only when an approved supplier-caused flag exists; null until investigated |

## Close and provenance

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `closed_at` | timestamp with zone or null | Required when `closed` | |
| `closed_by` | string or null | Required when `closed` | Asked, never inferred |
| `closed_without_effectiveness_check` | boolean | Required when `closed` | True when `effectiveness_check` was empty. Shown, not blocked |
| `first_recorded_at` | timestamp with zone | Required | Kept from the first write |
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
| `status: closed` | Out of every open count, in a collapsed section |

Banner, always: *"Eviduje incidenty zapsané přes tento plugin od <datum
nejstaršího first_recorded_at>. Není to celá HACCP evidence podniku."*
