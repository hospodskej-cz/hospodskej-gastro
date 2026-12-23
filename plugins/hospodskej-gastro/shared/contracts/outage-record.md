# Outage record

One stoppage of one piece of equipment. **The record is the row the report
prints, with no transformation in between**, so a stoppage is never counted
twice or dropped. Hospodskej models no equipment records, so these files are
the only outage log the report has.

| | |
|---|---|
| Producer | `equipment-breakdown` |
| Consumer | `morning-report` (Chain 4, `breakdown-to-morning-report`; Chain 3's report too when the day has records); `equipment-breakdown` batch mode |
| Stored as | `report-output/records/outage/<outage_ref>.yaml`. An update (it ended, the technician came) overwrites the file |
| Key | `outage_ref` = `<venue_id>_<equipment_id>_<started_at as YYYYMMDDTHHMM>` |

## The stoppage

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `outage_ref` | string | Required | The key above |
| `venue_id` / `venue_name` | string | Required | |
| `equipment_id` | string, normalized | Required | Stable slug for joining: `myčka-bar` → `mycka-bar` |
| `equipment_verbatim` | string | Required | As the venue calls it, with make and model from the plate |
| `equipment_class` | enum | Required | `dishwasher`, `glasswasher`, `espresso_machine`, `grinder`, `combi_oven`, `oven`, `fryer`, `hob`, `fridge`, `cold_room`, `freezer`, `ice_machine`, `beer_system` (taps, python cooler, lines, CO2), `pos_terminal`, `printer`, `card_terminal`, `extraction`, `other` |
| `station` | string | Degrades | As in setup |
| `started_at` | timestamp with zone | Required | |
| `started_at_basis` | enum | Required | `reported` (someone said when), `estimated` (the earliest plausible time used), `from_data` (POS gap, logger) |
| `ended_at` | timestamp with zone or null | Degrades | **Null means still down.** |
| `duration_minutes` | integer or null | Degrades | Computed in code. **Null while `ended_at` is null, never 0** |
| `business_day` | date | Required | The business day it started in, per the boundary in setup |
| `status` | enum | Required | `down`, `workaround` (running on a substitute), `restored` |
| `symptom_verbatim` | string | Required | In the reporter's words |
| `error_codes` | list of strings | Degrades | Exactly as displayed; empty list when none shown |
| `source_ref` | string | Required | The conversation, photo or note |

## Service impact

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `items_86` | list of strings | Degrades | POS product names taken off sale, verbatim, confirmed by the chef or bar lead. Empty list = confirmed nothing; null = not yet asked |
| `workaround` | string or null | Degrades | |
| `food_at_risk` | boolean or null | Required | True when cold or hot holding is down. Null = not assessed, never read as false |
| `food_at_risk_incident_ref` | string or null | Required when `food_at_risk` | The incident, or `"předáno incident-writeup"` until it has a ref |

The record carries **no money**. `morning-report` prices the minutes from
`outage_cost_per_hour` (`../secrets-and-rates.md`).

## Safety, diagnosis and approval

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `safety_flagged` | boolean | **Required** | Missing is unknown, never false |
| `safety_reason` | string | Required | Which trigger and its evidence (`../../skills/equipment-breakdown/reference/safety-first.md`), or *"žádný z bezpečnostních signálů"* |
| `leading_cause` | string or null | Optional | Top-ranked candidate |
| `leading_cause_confidence` | enum or null | Optional | `high`, `medium`, `low`. Never a percentage |
| `cited_evidence` | list of strings | Optional | What stands behind the leading cause |
| `diagnosis_state` | enum | Required | `advisory`, `technician_confirmed`, `superseded` |
| `technician_step` | enum | Required | `confirmed` (whoever worked on the machine confirmed or corrected the cause), `pending` (waiting for them), `skipped` (folded into the report before anyone looked) |
| `service_call` | enum | Required | `drafted`, `held` (DRŽENO, e.g. no service contact), `not_needed` |
| `pm_suggested` | boolean | Optional | A preventive-maintenance change was drafted |
| `approval_state` | enum | Required | `draft` until whoever worked on the machine or the manager confirms the record, then `approved` |
| `approved_by` | string | Required | As given, asked; else `not given` |
| `approved_at` | timestamp with zone or null | Degrades | |
| `recorded_at` | timestamp with zone | Required | |

## How `morning-report` reads it

| Situation | What the report does |
|---|---|
| `ended_at` and `duration_minutes` null | Leads the exceptions as "stále mimo provoz"; excluded from minutes totals, exclusion stated |
| `safety_flagged` true | Goes into the safety lines above the freshness line |
| `safety_flagged` absent | Shown as "bezpečnost neověřena", never as safe |
| `diagnosis_state: advisory` | Cause printed as "pravděpodobná příčina (neověřeno)", with `technician_step` beside it |
| `items_86` null | "co se stáhlo z nabídky: nezjištěno", never "nic" |
| `food_at_risk` true | Points to the incident; the report does not judge the food |
| Rate not set | Minutes only; names `outage_cost_per_hour` once |
| A POS outage and a gap in the POS sales for the same window | One event, counted once: matched on `equipment_id` and `started_at` within the same `business_day`, and said so |
| No outage records for the day | Says "žádné záznamy o poruchách", which is not "žádné poruchy" |
