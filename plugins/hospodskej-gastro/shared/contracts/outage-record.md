# Outage record

One stoppage of one piece of equipment (a dishwasher, an espresso machine, a
combi oven, a fridge, a tap line, a POS terminal), handed from
`equipment-breakdown` to `morning-report` so that a machine that died at 19:10
on Saturday is in Sunday morning's report with what it took off the menu,
not forgotten by the time anyone reads the numbers. **The record is the row
the report prints, with no transformation in between**: if the report had to
reshape it, the same stoppage would sooner or later be counted twice or
dropped. Hospodskej models no equipment or maintenance records, so these
files are the only outage log the report has.

`contract_version: 1`

| | |
|---|---|
| Producer | `equipment-breakdown` |
| Consumer | `morning-report` (Chain 4, `breakdown-to-morning-report`; also Chain 3's report when records exist for the day); `equipment-breakdown` batch mode reads past records |
| Stored as | `report-output/records/outage/<outage_ref>.yaml` in the working folder. Updating a stoppage (it ended, the technician came) overwrites the same file |
| Key | `outage_ref` = `<venue_id>_<equipment_id>_<started_at as YYYYMMDDTHHMM>` |

## The stoppage

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `outage_ref` | string | Required | The key above |
| `venue_id` / `venue_name` | string | Required | Rule 7 |
| `equipment_id` | string, normalized | Required | Stable slug used for joining: `myčka-bar` → `mycka-bar` |
| `equipment_verbatim` | string | Required | As the venue calls it, with make and model when on the plate: *"myčka na sklo u baru (podstolová, štítek: model GW-40)"* |
| `equipment_class` | enum | Required | See enums |
| `station` | string | Degrades | Bar, kitchen, pass, cellar, as in setup |
| `started_at` | timestamp with zone | Required | Rule 4 |
| `started_at_basis` | enum | Required | `reported` (someone said when), `estimated` (*"někdy během večera"*, the earliest plausible time used), `from_data` (POS gap, logger) |
| `ended_at` | timestamp with zone or null | Degrades | **Null means still down.** |
| `duration_minutes` | integer or null | Degrades | Computed in code from the two timestamps. **Null while `ended_at` is null, never 0** |
| `business_day` | date | Required | The venue's business day the stoppage started in, per the day boundary in setup |
| `status` | enum | Required | `down`, `workaround` (running on a substitute), `restored` |
| `symptom_verbatim` | string | Required | In the reporter's words: *"nepouští vodu, bliká 03"* |
| `error_codes` | list of strings | Degrades | Exactly as displayed. Empty list when the machine shows none |
| `source_ref` | string | Required | Rule 6: the conversation, photo or note this came from |

## Service impact

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `items_86` | list of strings | Degrades | POS product names taken off sale, verbatim, as confirmed by the chef or bar lead. Empty list = confirmed nothing; null = not yet asked |
| `workaround` | string or null | Degrades | *"sklo myjeme ručně ve dřezu podle sanitačního řádu"* |
| `food_at_risk` | boolean or null | Required | True when cold or hot holding is down. Null = not assessed, never read as false |
| `food_at_risk_incident_ref` | string or null | Required when `food_at_risk` | The incident it was handed to, or `"předáno incident-writeup"` until it has a ref |

The record carries **no money**. `morning-report` prices the minutes from
`GASTRO_OUTAGE_COST_PER_HOUR` (`../secrets-and-rates.md`), so one rate is
applied in one place; without the rate it reports minutes only.

## Safety and diagnosis

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `safety_flagged` | boolean | **Required** | A missing value is unknown, never false |
| `safety_reason` | string | Required | Which trigger and its evidence (`../../skills/equipment-breakdown/reference/safety-first.md`), or *"žádný z bezpečnostních signálů"* |
| `leading_cause` | string or null | Optional | Top-ranked candidate, as text |
| `leading_cause_confidence` | enum or null | Optional | `high`, `medium`, `low`. Never a percentage |
| `cited_evidence` | list of strings | Optional | Service-book entries, technician reports, service invoices, manual pages behind the leading cause |
| `diagnosis_state` | enum | Required | `advisory`, `technician_confirmed`, `superseded` |
| `technician_step` | enum | Required | `confirmed` (the person who worked on the machine confirmed or corrected the cause), `pending` (waiting for them), `skipped` (no one has looked yet and the record was folded in anyway) |
| `service_call` | enum | Required | `drafted`, `held` (DRŽENO, e.g. no service contact), `not_needed` |
| `pm_suggested` | boolean | Optional | Whether a preventive-maintenance change was drafted |

## Approval and provenance (rule 8)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `approval_state` | enum | Required | `draft` until the person who worked on the machine or the manager confirms the record, then `approved` |
| `approved_by` | string | Required | As given, asked; else `not given` |
| `approved_at` | timestamp with zone or null | Degrades | |
| `recorded_at` | timestamp with zone | Required | |

## Enums

`equipment_class`: `dishwasher`, `glasswasher`, `espresso_machine`,
`grinder`, `combi_oven`, `oven`, `fryer`, `hob`, `fridge`, `cold_room`,
`freezer`, `ice_machine`, `beer_system` (taps, python cooler, lines, CO2),
`pos_terminal`, `printer`, `card_terminal`, `extraction`, `other`.

## How `morning-report` reads it

| Situation | What the report does |
|---|---|
| `ended_at` and `duration_minutes` null | Leads the exceptions as "stále mimo provoz"; excluded from any minutes total, and the exclusion is stated |
| `safety_flagged` true | Goes into the safety lines above the freshness line |
| `safety_flagged` absent | Shown as "bezpečnost neověřena", never as safe |
| `diagnosis_state: advisory` | Cause printed as "pravděpodobná příčina (neověřeno)", with `technician_step` beside it |
| `items_86` null | "co se stáhlo z nabídky: nezjištěno", never "nic" |
| `food_at_risk` true | Points to the incident; the report does not judge the food |
| Rate not set | Minutes only; names `GASTRO_OUTAGE_COST_PER_HOUR` once |
| A POS outage and a gap in the POS sales for the same window | One event, counted once: matched on `equipment_id` and `started_at` within the same `business_day`, and the report says so |
| No outage records for the day | Says "žádné záznamy o poruchách", which is not "žádné poruchy" |

## Worked example

Saturday evening, the bar glasswasher, still down when the report runs:

```yaml
contract_version: 1
outage_ref: bistro-u-lipy_mycka-bar_20261219T1910
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
equipment_id: mycka-bar
equipment_verbatim: "myčka na sklo u baru (podstolová, štítek: model GW-40)"
equipment_class: glasswasher
station: bar
started_at: 2026-12-19T19:10:00+01:00
started_at_basis: reported
ended_at: null
duration_minutes: null
business_day: 2026-12-19
status: workaround
symptom_verbatim: "nenapouští vodu, na displeji bliká 03, pod myčkou louže"
error_codes: ["03"]
source_ref: "konverzace 19. 12. 19:25, foto IMG_2290"

items_86: []
workaround: "sklo myjeme ručně ve dřezu podle sanitačního řádu, točíme do čistých sklenic z kuchyně"
food_at_risk: false
food_at_risk_incident_ref: null

safety_flagged: true
safety_reason: "voda na podlaze u elektrického spotřebiče; jistič myčky vypnut vedoucím baru v 19:20"
leading_cause: "ucpaný nebo zamrzlý přívod vody / vadný napouštěcí ventil"
leading_cause_confidence: low
cited_evidence: ["servisní sešit 3. 9. 2026: 'vyměněn napouštěcí ventil'", "manuál GW-40 s. 41, chyba 03"]
diagnosis_state: advisory
technician_step: pending
service_call: drafted
pm_suggested: false

approval_state: draft
approved_by: "not given"
approved_at: null
recorded_at: 2026-12-19T19:40:00+01:00
```

Note `items_86: []` (the bar lead confirmed nothing comes off the menu) next
to `duration_minutes: null` (still down). The first is a checked zero, the
second is unknown, and the report prints them differently.
