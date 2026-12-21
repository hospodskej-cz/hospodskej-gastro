# Incident

The formal record that something in a venue did not meet the venue's own
rule: a foreign object or an allergen reaction at a table, a suspected food
poisoning, a cold room above its limit, a delivery rejected or accepted out of
spec, expired stock found in use, a cleaning or pest finding. It answers five
questions in order (what was found, against which rule, how much is suspect,
where all of it is, has it happened before) and hands them to `root-cause`
without any reshaping. A record that cannot cite its rule is blocked, not
filled in.

`contract_version: 1`

| | |
|---|---|
| Producer | `incident-writeup` |
| Consumers | `root-cause` (Chains 2 and 5), `incident-register-record` (copied by `incident-writeup`), the chains `incident-to-corrective-action` and `incident-to-alternate-supplier` |
| Stored as | `report-output/records/incident/<venue_id>_<incident_ref>.yaml` in the working folder (next to `venue-setup.md`). A re-run on the same incident overwrites it |

## Identification

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `incident_ref` | string | Required | `2026-0042`: year and a 4-digit sequence taken from the register (highest for the year + 1). If the register cannot be read, the venue's own number when given, else provisional `navrh-<YYYYMMDD>-<HHMM>` |
| `ref_provisional` | boolean | Required | True for a `navrh-` ref. The register shows it as provisional |
| `venue_id` / `venue_name` | string | Required | Rule 7. One incident, one venue |
| `incident_type` | enum | Required | See enums |
| `title` | string | Required | One Czech line naming the condition, never a person: *"Kuřecí prsa z dodávky převzata při 9,4 °C"* |
| `template_used` | string | Required | The venue's template name, or `neutral` |

## What was found

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `detected_at` | timestamp with zone | Required | When the venue first knew. Chain 5's first timestamp. A review read three days later is detected then, not on the visit day |
| `occurred_window` | object `{start, end}` or null | Degrades | When it most likely happened: the meal, or last good reading to first bad one. Null reads "neznámo" |
| `found_at_verbatim` | string | Optional | As said: *"kolem půl desáté"* |
| `reported_by_role` | string | Required | `host`, `kuchař ranní směny`, `řidič dodavatele`, `firma DDD` |
| `reported_by_name` | string or null | Optional | Only as the user gave it. Never looked up in shifts, never copied to the register |
| `channel` | enum | Required | `in_person`, `phone`, `email`, `review`, `staff_observation`, `receiving_check`, `inspection`, `other` |
| `condition_verbatim` | string | Required | Exactly as reported, rule 3 |
| `condition_summary` | string | Required | Normalized one line |
| `measurements` | list | Degrades | Each: `what`, `value`, `unit`, `instrument` (probe, fridge display, data logger, infrared), `instrument_id`, `instrument_last_checked` (date or null), `measured_where` (`product_core`, `air`, `surface`, `water`), `measured_at`, `measured_by_role`, `source_ref` |
| `is_subjective` | boolean | Required | Smell, look, taste. No measured value to trend |
| `guest_harm` | enum | Required | `none_reported`, `reported`, `unknown` |
| `guest_contact_on_file` | string or null | Optional | **Where** the contact is (*"rezervace Bookio"*, *"e-mail stížnosti"*), never the contact itself |
| `safety_instruction_given` | string or null | Degrades | The safety line that opened the write-up |
| `evidence` | list | Degrades | Each: `kind` (photo, label, delivery note, logger export, DDD protocol, kept sample), `ref`, `kept_where` |
| `supplier` | object or null | Degrades | `supplier_id`, `supplier_name_verbatim`, `delivery_ref` (invoice or delivery-note number, verbatim), `delivered_at` |
| `station` | string or null | Degrades | Kitchen, bar, pass, cold room, cellar, as the setup names it |

## The rule

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `requirement_cited` | object or null | **Required to proceed** | `source_type` (`haccp_plan`, `sop`, `wiki_article`, `cleaning_plan`, `supplier_terms`, `regulation`), `document`, `locator`, `stated_requirement` (verbatim), `version_in_force`, `version_basis`, `read_at` |
| `requirement_not_located` | boolean | Required | True: `requirement_cited` is null and the incident is `blocked` |
| `requirement_searched` | list of strings | Required when not located | What was searched and how, so nobody repeats it |

## Scope

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `suspect_items` | list | Required | Each: `item_verbatim`, `item_normalized`, `stock_item_id` or null, `batch_ref` (label, šarže or production batch, verbatim) or null, `prep_date` or null, `delivery_ref` or null, `station` or null |
| `scope_basis` | enum | Required | `single_portion`, `prep_batch`, `delivery`, `storage_unit`, `station_time_window`, `widened_incomplete_traceability` |
| `scope_reasoning` | string | Required | Why this scope and not a narrower one |
| `traceability_complete` | boolean | Required | |
| `traceability_gaps` | list of strings | Required when incomplete | *"bez štítku s datem výroby"* |
| `attribution_basis` | enum or null | Degrades | `recorded` (label, prep sheet), `fefo_model` (Hospodskej assigns consumption to the earliest-expiring batch by rule, not by what the cook took), `stated` |
| `qty_suspect` / `qty_suspect_unit` | number or null / string | Required | Null only with `qty_suspect_reason` |
| `qty_suspect_is_minimum` | boolean | Required | True prints "nejméně" everywhere |
| `qty_suspect_reason` | string or null | Required when qty is null | |
| `time_window` | object `{start, end}` or null | Degrades | Suspect window, with zone |

## Locations (containment)

`locations` always holds **exactly five entries**, in this order (guest side
first): `served_to_guests`, `in_service_now`, `in_prep_or_storage`,
`at_or_returned_to_supplier`, `discarded`.

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `location` | enum | Required | One of the five |
| `checked` | boolean | Required | False: nobody looked. Never read as zero |
| `qty` / `unit` | number or null / string or null | Required field | Null whenever `checked` is false. `0` only after someone looked |
| `action` | string | Required | Containment for this place |
| `urgency` | enum | Required | `immediate`, `same_day`, `routine` |
| `owner_role` | string or null | Required field, null until assigned | A role, never a name |
| `done_at` | timestamp with zone or null | Degrades | When the action was reported done |
| `source_ref` | string | Required | Where the quantity came from, rule 6 |

## History

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `history_searched` | list | Required | Each: `source`, `query`, `window`, `result_count`, `available` |
| `recurrence` | enum | Required | See enums |
| `prior_incidents_found` | integer or null | Required | Null only with `no_searchable_history` |
| `related_records` | list | Degrades | Each: `ref`, `date`, `source`, `matched_on` (type, item, supplier, station, storage unit), `prior_fix`, `fix_held` (true, false or null) |

## Notifications

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `notifications` | list | Required (may be empty, never absent) | Each: `party` (`guest`, `supplier`, `authority`), `assessment` (`needed`, `consider`, `not_needed`), `reason`, `state` (`drafted`, `held`, `not_drafted`), `held_reason`, `deadline` (only from a document read, with its source) or null, `draft_ref` |

There is no `sent` state. Sending is done by a person, outside this record.

## Approval and provenance

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `status` | enum | Required | `blocked`, `awaiting_approval`, `open`, `closed` |
| `approval_state` | enum | Required | `draft`, `approved`, `rejected`, rule 8 |
| `approved_by` | string | Required | Asked, never inferred; else `not given` |
| `approved_at` | timestamp with zone or null | Degrades | |
| `recorded_at` | timestamp with zone | Required | |
| `source_refs` | list of strings | Required | Every tool call and file used |

## Enums

- `incident_type`: `guest_foreign_object`, `guest_allergen_reaction`,
  `guest_suspected_illness`, `cold_holding_excursion`, `delivery_rejected`,
  `delivery_accepted_out_of_spec`, `expired_stock_in_use`, `cleaning_finding`,
  `pest_finding`, `other`.
- `recurrence`: `first_occurrence` (sources searched, nothing found),
  `recurrence_prior_fix_held` (it happened before, the fix worked, this is
  new), `recurrence_prior_fix_failed`, `recurrence_fix_unknown` (it happened
  before, no fix on record to judge), `no_searchable_history` (no source could
  be searched). `no_searchable_history` is never read as `first_occurrence`.

## Consumer rules

| Situation | What `root-cause` does |
|---|---|
| `requirement_not_located` true | Runs evidence and candidates as a draft; no corrective-action plan, guest reply or flag. Points back to `incident-writeup` |
| `approval_state` not `approved` | Same as above. Chain 2 and 5 do not pass gate 1 |
| A location with `checked: false` | Carries it forward as open; never closes it by omission |
| `qty_suspect_is_minimum` true | Prints "nejméně" in every output, never narrows |
| `recurrence` `recurrence_prior_fix_failed` | Weighs it heavily and must say why the earlier fix did not hold |

## Worked example

```yaml
contract_version: 1
incident_ref: "2026-0042"
ref_provisional: false
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
incident_type: delivery_accepted_out_of_spec
title: "Kuřecí prsa z dodávky převzata při 9,4 °C"
template_used: "Záznam o mimořádné události (šablona podniku)"

detected_at: 2026-12-18T10:40:00+01:00
occurred_window: { start: 2026-12-18T10:02:00+01:00, end: 2026-12-18T10:40:00+01:00 }
found_at_verbatim: "asi za půl hodiny po závozu"
reported_by_role: "šéfkuchař"
reported_by_name: null
channel: staff_observation
condition_verbatim: "Kuře z dnešní dodávky bylo na dotek teplé, vpich 9,4 °C."
condition_summary: "Chlazená kuřecí prsa 9,4 °C v jádře, 38 minut po převzetí"
measurements:
  - { what: "teplota v jádře, 3 ze 3 balení", value: 9.4, unit: "°C", instrument: probe, instrument_id: "vpich. teploměr kuchyně 1", instrument_last_checked: 2026-12-01, measured_where: product_core, measured_at: 2026-12-18T10:40:00+01:00, measured_by_role: "šéfkuchař", source_ref: "foto IMG_2231" }
  - { what: "ostatní zboží v boxu 2", value: 3.6, unit: "°C", instrument: probe, instrument_id: "vpich. teploměr kuchyně 1", instrument_last_checked: 2026-12-01, measured_where: product_core, measured_at: 2026-12-18T10:44:00+01:00, measured_by_role: "šéfkuchař", source_ref: "foto IMG_2233" }
is_subjective: false
guest_harm: none_reported
guest_contact_on_file: null
safety_instruction_given: "Kuře zatím nepoužívat, oddělit a označit, box zavřít."
evidence:
  - { kind: delivery_note, ref: "DL 2026/18812", kept_where: "šanon příjem" }
  - { kind: kept_sample, ref: "1 balení, štítek incident 2026-0042", kept_where: "box 2, spodní police" }
supplier: { supplier_id: drubez-vzorova, supplier_name_verbatim: "Drůbež Vzorová s.r.o.", delivery_ref: "DL 2026/18812", delivered_at: 2026-12-18T10:02:00+01:00 }
station: "kuchyně, příjem"

requirement_cited:
  source_type: haccp_plan
  document: "HACCP-plan-U-Lipy-v3.pdf"
  locator: "s. 7, KB 1 Příjem zboží"
  stated_requirement: "Chlazené maso a drůbež převzít jen do +4 °C v jádře, jinak nepřevzít a zapsat."
  version_in_force: "v3, platnost od 1. 3. 2026"
  version_basis: "titulní strana dokumentu; manažer potvrdil, že v3 platila 18. 12."
  read_at: 2026-12-18T11:05:00+01:00
requirement_not_located: false
requirement_searched: []

suspect_items:
  - { item_verbatim: "Kuř. prsa chl. vak. 2kg", item_normalized: "kureci-prsa-chlazena", stock_item_id: "a3f0c2d1-...", batch_ref: "šarže L2312 (štítek)", prep_date: null, delivery_ref: "DL 2026/18812", station: "kuchyně" }
scope_basis: delivery
scope_reasoning: "Všech 5 balení přijelo jedním závozem na jednom dodacím listu a měřená 3 ze 3 jsou nad limitem; podezřelá je celá dodávka, ne jen změřená balení."
traceability_complete: true
traceability_gaps: []
attribution_basis: recorded
qty_suspect: 10
qty_suspect_unit: kg
qty_suspect_is_minimum: false
qty_suspect_reason: null
time_window: { start: 2026-12-18T10:02:00+01:00, end: 2026-12-18T10:40:00+01:00 }

locations:
  - { location: served_to_guests, checked: true, qty: 0, unit: kg, action: "Nic. Pokladna nemá do 10:40 žádné kuřecí jídlo, oběd od 11:00.", urgency: immediate, owner_role: null, done_at: 2026-12-18T10:50:00+01:00, source_ref: "export pokladny 18. 12. do 10:50" }
  - { location: in_service_now, checked: true, qty: 0, unit: kg, action: "Nic na výdeji.", urgency: immediate, owner_role: null, done_at: 2026-12-18T10:50:00+01:00, source_ref: "šéfkuchař, ústně" }
  - { location: in_prep_or_storage, checked: true, qty: 10, unit: kg, action: "4,2 kg v marinádě a 5,8 kg v přepravce oddělit, označit 'incident 2026-0042, nepoužívat', box 2 spodní police.", urgency: immediate, owner_role: "šéfkuchař", done_at: 2026-12-18T10:55:00+01:00, source_ref: "převážení 10:52" }
  - { location: at_or_returned_to_supplier, checked: true, qty: 0, unit: kg, action: "Nic zatím nevráceno. Reklamace připravena, odvoz domluví manažer.", urgency: same_day, owner_role: null, done_at: null, source_ref: "DL 2026/18812" }
  - { location: discarded, checked: true, qty: 0, unit: kg, action: "Nic nevyhazovat před reklamací; o likvidaci rozhodne manažer.", urgency: routine, owner_role: null, done_at: null, source_ref: "šéfkuchař, ústně" }

history_searched:
  - { source: "Registr incidentů", query: "dodavatel drubez-vzorova", window: "2026-01-01..2026-12-18", result_count: 1, available: true }
  - { source: "list_tasks include_done", query: "teplé, příjem, kuře", window: "90 dní", result_count: 0, available: true }
  - { source: "recenze a stížnosti", query: "-", window: "-", result_count: null, available: false }
recurrence: recurrence_prior_fix_failed
prior_incidents_found: 1
related_records:
  - { ref: "2026-0031", date: 2026-12-11, source: "Registr incidentů", matched_on: "stejný dodavatel, stejná položka", prior_fix: "měřit při příjmu, nad limit nepřevzít", fix_held: false }

notifications:
  - { party: supplier, assessment: needed, reason: "zboží převzato nad limitem, podruhé za 7 dní", state: drafted, held_reason: null, deadline: null, draft_ref: "reklamace-2026-0042-v1.docx" }
  - { party: guest, assessment: not_needed, reason: "nic nebylo vydáno", state: not_drafted, held_reason: null, deadline: null, draft_ref: null }
  - { party: authority, assessment: not_needed, reason: "nic nebylo vydáno; rozhoduje majitel", state: not_drafted, held_reason: null, deadline: null, draft_ref: null }

status: open
approval_state: approved
approved_by: "Jana Malá, provozní"
approved_at: 2026-12-18T11:30:00+01:00
recorded_at: 2026-12-18T11:12:00+01:00
source_refs: ["foto IMG_2231", "foto IMG_2233", "DL 2026/18812", "HACCP-plan-U-Lipy-v3.pdf s. 7", "export pokladny 18. 12.", "Registr incidentů"]
```

Note `served_to_guests` reads `checked: true, qty: 0`: someone looked at the
POS. Had nobody looked, it would read `checked: false, qty: null`, and the
table would say "nezkontrolováno", never "0".
