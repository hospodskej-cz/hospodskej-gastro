# Supplier-caused flag

The one hand-off in this plugin that crosses from the kitchen into purchasing:
an investigated incident whose leading cause points at purchased goods, handed
to `supplier-sourcing` so the venue starts looking for an alternative before
the next warm delivery, not after the third. **It is a commercially serious
claim**: it says a named supplier caused a food-safety or quality problem. So
it is raised only when the leading candidate points at the goods and is not
tied, it always carries the evidence against it and the competing candidates,
and it does nothing until a named person approves it.

`contract_version: 1`

| | |
|---|---|
| Producer | `root-cause` |
| Consumer | `supplier-sourcing` (Chain 5, `incident-to-alternate-supplier`) |
| Stored as | `report-output/records/supplier-caused-flag/<venue_id>_<incident_ref>.yaml`. A re-run overwrites it |

## When it exists at all

`root-cause` emits a flag only when **both** hold: the top-ranked candidate
chain runs through purchased goods (the delivery, the batch, the packaging,
the supplier's transport), and it is **not tied** with a candidate that does
not. A tie is reported in the investigation with the test that would separate
the two, and no flag is written until that test has run.

## The determination

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `flag_ref` | string | Required | `<venue_id>_<incident_ref>`, the file key. `supplier-bid.md` cites it as `triggered_by.flag_ref` |
| `venue_id` / `venue_name` | string | Required | Rule 7 |
| `incident_ref` | string | Required | The originating incident |
| `root_cause_ref` | string or null | Degrades | The corrective-action plan, when drafted |
| `determination` | enum | Required | `supplier_caused`, `supplier_contributing` |
| `confidence` | enum | Required | `high`, `medium`, `low` |
| `is_leading_candidate` | boolean | Required | Must be `true`. A consumer receiving `false` blocks: the flag was raised against its own rule |
| `tied` | boolean | Required | Must be `false`. A consumer receiving `true` blocks |
| `competing_candidates` | list of strings | **Required** | Each other candidate and its standing, one line each |
| `evidence_for` | list of strings | Required | Each citing its source, rule 6 |
| `evidence_against` | list of strings | **Required, may be empty** | Present even when nothing contradicts; empty means "nothing found", stated |
| `recurrence` | enum | Degrades | As in `incident.md`. `no_searchable_history` is never a first occurrence |
| `prior_incidents_same_supplier` | integer or null | Degrades | Null when history could not be searched |
| `guest_affected` | boolean or null | Required | True when suspect goods reached guests; null when `served_to_guests` was not checked |

## What was supplied, and by whom

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `supplier_id` / `supplier_name_verbatim` | string | Required | Rule 3. No flag without a named supplier |
| `item_normalized` / `item_verbatim` | string | Required | As on the invoice line and as in stock |
| `stock_item_id` | string or null | Degrades | Hospodskej stock item, when known |
| `delivery_ref` | string or null | Degrades | Invoice or delivery-note number, verbatim |
| `delivered_at` | timestamp with zone or null | Degrades | |
| `batch_ref` | string or null | Degrades | Šarže or label, verbatim |
| `qty_affected` / `unit` | number or null / string | Degrades | Rule 5 |
| `item_spec` | string or null | **Required for sourcing** | What an alternative must supply, in words a supplier can quote: product, pack, unit, quality and delivery condition, with the venue's rule it comes from. *"Kuřecí prsní řízky chlazené, vakuově, balení 2 kg; při dodání max. +4 °C v jádře (HACCP plán v3, s. 7)"* |

## Chain 5 timestamps: three, not two

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `detected_at` | timestamp with zone | Required | Copied unchanged from the incident. Opens the window |
| `cause_determined_at` | timestamp with zone | **Required** | Stamped by `root-cause` when it raises this flag for approval. The middle stamp |

**The third stamp, `sourcing_started_at`, is not on this contract on
purpose.** It belongs to `supplier-sourcing`, which consumes this flag and
cannot write back into a payload it received. It records the stamp on its own
sourcing record when the first price request is drafted for release.

The window is measured in two segments: detection and investigation
(`detected_at` → `cause_determined_at`, owned by `incident-writeup` and
`root-cause`), then the hand-off (`cause_determined_at` →
`sourcing_started_at`, owned by `supplier-sourcing`, including the wait for
approval). **`cause_determined_at` is the stamp most likely to be dropped and
the only one that cannot be reconstructed afterwards**; without it the two
segments collapse into one number and the dead time between "we know it is
the supplier" and "somebody asked another supplier" disappears.

## Approval (rule 8)

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `approval_state` | enum | Required | `draft`, `approved`, `rejected` |
| `approved_by` | string | **Required to act** | A named person, asked: *"Kdo potvrzuje, že příčinou je dodavatel?"* `not given` blocks |
| `approved_at` | timestamp with zone or null | Required to act | |

## What the consumer does

| Situation | What `supplier-sourcing` does |
|---|---|
| `approval_state` not `approved`, or `approved_by` is `not given` | **Blocks.** Reports the flag as a finding that needs a named owner |
| `is_leading_candidate` false or `tied` true | **Blocks.** The flag was raised against its own rule |
| `item_spec` null | **Blocks** the price request and asks for the spec; a request without it returns quotes that cannot be compared |
| `supplier_id` absent | Blocks |
| `evidence_against` absent as a field | Blocks: the producer skipped its own discipline |
| `evidence_against` empty | Degrades: proceeds and says no contradicting evidence was found |
| `confidence` low or `determination` `supplier_contributing` | Degrades: labels the search as precautionary, not as a response to a proven supplier failure |
| `recurrence` `no_searchable_history` | Degrades: says history could not be searched |

On receipt, in order: check the gate; check single-supplier risk (is this the
only supplier of the item in `list_suppliers` and recent invoices? that is
the finding, often more urgent than the request); stamp
`sourcing_started_at`; draft requests, which nothing sends until a person
releases them. The complaint to the current supplier (reklamace) is a
separate draft from `incident-writeup` and is released by a person too.

## Worked example

```yaml
contract_version: 1
flag_ref: bistro-u-lipy_2026-0042
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
incident_ref: "2026-0042"
root_cause_ref: "napravna-opatreni-2026-0042-v1.docx"
determination: supplier_caused
confidence: medium
is_leading_candidate: true
tied: false
competing_candidates:
  - "Ohřátí na naší straně mezi převzetím a uložením (2.): proti mluví 3 minuty mezi dodacím listem a převzetím a uložení do boxu do 10:10 podle šéfkuchaře; nelze vyloučit, protože při příjmu se neměřilo."
  - "Chybné měření (3.): teploměr ověřen v ledové vodě 1. 12., ostatní zboží v boxu 3,6 °C stejným teploměrem."
evidence_for:
  - "3 ze 3 balení 9,4 °C v jádře v 10:40 (foto IMG_2231); ostatní zboží v boxu 2 3,6 °C (IMG_2233)."
  - "Stejný dodavatel a položka 11. 12.: příjem zapsán 7,8 °C (incident 2026-0031)."
evidence_against:
  - "Teplota při převzetí v 10:05 nebyla změřena, takže 38 minut na naší straně nelze z dat vyloučit."
recurrence: recurrence_prior_fix_failed
prior_incidents_same_supplier: 1
guest_affected: false

supplier_id: drubez-vzorova
supplier_name_verbatim: "Drůbež Vzorová s.r.o."
item_normalized: kureci-prsa-chlazena
item_verbatim: "Kuř. prsa chl. vak. 2kg"
stock_item_id: "a3f0c2d1-..."
delivery_ref: "DL 2026/18812"
delivered_at: 2026-12-18T10:02:00+01:00
batch_ref: "L2312"
qty_affected: 10
unit: kg
item_spec: "Kuřecí prsní řízky chlazené, vakuově, balení 2 kg; při dodání max. +4 °C v jádře (HACCP-plan-U-Lipy-v3.pdf, s. 7)"

detected_at: 2026-12-18T10:40:00+01:00
cause_determined_at: 2026-12-19T09:10:00+01:00

approval_state: approved
approved_by: "Petr Lípa, majitel"
approved_at: 2026-12-19T12:20:00+01:00
```

Note `evidence_against` is not empty even though the flag was approved: the
supplier is asked to explain a measured fact, not told it is proven guilty.
