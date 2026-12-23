# Incident

The record that something in a venue did not meet the venue's own rule. A
record that cannot cite its rule is blocked, not filled in.

| | |
|---|---|
| Producer | `incident-writeup` |
| Consumers | `root-cause` (Chains 2 and 5); `incident-register-record`, copied by `incident-writeup` |
| Stored as | `report-output/records/incident/<venue_id>_<incident_ref>.yaml`. A re-run overwrites it |

## Identification

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `incident_ref` | string | Required | `2026-0042`: year and the register's highest number for it + 1. Register unreadable: the venue's own number when given, else provisional `navrh-<YYYYMMDD>-<HHMM>` |
| `ref_provisional` | boolean | Required | True for `navrh-` |
| `venue_id` / `venue_name` | string | Required | One incident, one venue |
| `incident_type` | enum | Required | `guest_foreign_object`, `guest_allergen_reaction`, `guest_suspected_illness`, `cold_holding_excursion`, `delivery_rejected`, `delivery_accepted_out_of_spec`, `expired_stock_in_use`, `cleaning_finding`, `pest_finding`, `other` |
| `title` | string | Required | One Czech line naming the condition, never a person |
| `template_used` | string | Required | The venue's template name, or `neutral` |

## What was found

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `detected_at` | timestamp with zone | Required | When the venue first knew: a review is detected when read, not on the visit day. Chain 5's first timestamp |
| `occurred_window` | object `{start, end}` or null | Degrades | The meal, or last good reading to first bad one. Null reads "neznámo" |
| `found_at_verbatim` | string | Optional | *"kolem půl desáté"* |
| `reported_by_role` | string | Required | `host`, `kuchař ranní směny`, `řidič dodavatele` |
| `reported_by_name` | string or null | Optional | Only as the user gave it; never looked up in shifts or copied to the register |
| `channel` | enum | Required | `in_person`, `phone`, `email`, `review`, `staff_observation`, `receiving_check`, `inspection`, `other` |
| `condition_verbatim` | string | Required | Exactly as reported |
| `condition_summary` | string | Required | One line |
| `measurements` | list | Degrades | Each: `what`, `value`, `unit`, `instrument` (probe, fridge display, data logger, infrared), `instrument_id`, `instrument_last_checked` (date or null), `measured_where` (`product_core`, `air`, `surface`, `water`), `measured_at`, `measured_by_role`, `source_ref` |
| `is_subjective` | boolean | Required | Smell, look, taste |
| `guest_harm` | enum | Required | `none_reported`, `reported`, `unknown` |
| `guest_contact_on_file` | string or null | Optional | **Where** the contact is (*"rezervace Bookio"*), never the contact itself |
| `safety_instruction_given` | string or null | Degrades | The safety line that opened the write-up |
| `evidence` | list | Degrades | Each: `kind` (photo, label, delivery note, logger export, DDD protocol, kept sample), `ref`, `kept_where` |
| `supplier` | object or null | Degrades | `supplier_id`, `supplier_name_verbatim`, `delivery_ref` (invoice or delivery-note number, verbatim), `delivered_at` |
| `station` | string or null | Degrades | As the setup names it |

## The rule

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `requirement_cited` | object or null | **Required to proceed** | `source_type` (`haccp_plan`, `sop`, `wiki_article`, `cleaning_plan`, `supplier_terms`, `regulation`), `document`, `locator`, `stated_requirement` (verbatim), `version_in_force`, `version_basis`, `read_at` |
| `requirement_not_located` | boolean | Required | True: `requirement_cited` null, `status` `blocked` |
| `requirement_searched` | list of strings | Required when not located | What and how |

## Scope

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `suspect_items` | list | Required | Each: `item_verbatim`, `item_normalized`, `stock_item_id` or null, `batch_ref` (label, šarže or production batch, verbatim) or null, `prep_date` or null, `delivery_ref` or null, `station` or null |
| `scope_basis` | enum | Required | `single_portion`, `prep_batch`, `delivery`, `storage_unit`, `station_time_window`, `widened_incomplete_traceability` |
| `scope_reasoning` | string | Required | Why not a narrower one |
| `traceability_complete` | boolean | Required | |
| `traceability_gaps` | list of strings | Required when incomplete | |
| `attribution_basis` | enum or null | Degrades | `recorded` (label, prep sheet), `fefo_model` (Hospodskej's earliest-expiry rule, not what the cook took), `stated` |
| `qty_suspect` / `qty_suspect_unit` | number or null / string | Required | Null only with `qty_suspect_reason` |
| `qty_suspect_is_minimum` | boolean | Required | True prints "nejméně" in every output, never narrowed |
| `qty_suspect_reason` | string or null | Required when qty is null | |
| `time_window` | object `{start, end}` or null | Degrades | Suspect window |

## Locations (containment)

`locations` always holds **exactly five entries**, in this order:
`served_to_guests`, `in_service_now`, `in_prep_or_storage`,
`at_or_returned_to_supplier`, `discarded`.

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `location` | enum | Required | |
| `checked` | boolean | Required | False: nobody looked, printed "nezkontrolováno". Never read as zero |
| `qty` / `unit` | number or null / string or null | Required field | Null while `checked` is false; `0` only after someone looked |
| `action` | string | Required | Containment here |
| `urgency` | enum | Required | `immediate`, `same_day`, `routine` |
| `owner_role` | string or null | Required field, null until assigned | A role, never a name |
| `done_at` | timestamp with zone or null | Degrades | |
| `source_ref` | string | Required | Where the quantity came from |

## History and notifications

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `history_searched` | list | Required | Each: `source`, `query`, `window`, `result_count`, `available` |
| `recurrence` | enum | Required | `first_occurrence` (sources searched, nothing found), `recurrence_prior_fix_held` (the fix worked, this is new), `recurrence_prior_fix_failed`, `recurrence_fix_unknown` (no fix on record to judge), `no_searchable_history` (no source could be searched; never read as `first_occurrence`) |
| `prior_incidents_found` | integer or null | Required | Null only with `no_searchable_history` |
| `related_records` | list | Degrades | Each: `ref`, `date`, `source`, `matched_on` (type, item, supplier, station, storage unit), `prior_fix`, `fix_held` (true, false or null) |
| `notifications` | list | Required (may be empty, never absent) | Each: `party` (`guest`, `supplier`, `authority`), `assessment` (`needed`, `consider`, `not_needed`), `reason`, `state` (`drafted`, `held`, `not_drafted`), `held_reason`, `deadline` (only from a document read, with its source) or null, `draft_ref` |

There is no `sent` state: a person sends, outside this record.

## Approval and provenance

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `status` | enum | Required | `blocked`, `awaiting_approval`, `open`, `closed` |
| `approval_state` | enum | Required | `draft`, `approved`, `rejected` |
| `approved_by` | string | Required | Asked, never inferred; else `not given` |
| `approved_at` | timestamp with zone or null | Degrades | |
| `recorded_at` | timestamp with zone | Required | |
| `source_refs` | list of strings | Required | Every tool call and file |

## Consumer rules

| Situation | What `root-cause` does |
|---|---|
| `requirement_not_located` true, or `approval_state` not `approved` | Drafts evidence and candidates only: no corrective-action plan, guest reply or flag. Points back to `incident-writeup`; Chains 2 and 5 do not pass gate 1 |
| A location with `checked: false` | Carried forward as open, never closed by omission |
| `recurrence` `recurrence_prior_fix_failed` | Weighs it heavily and says why the earlier fix did not hold |
