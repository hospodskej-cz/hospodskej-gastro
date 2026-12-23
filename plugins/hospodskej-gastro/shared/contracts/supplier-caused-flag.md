# Supplier-caused flag

An investigated incident whose leading cause points at purchased goods. **It
is a commercially serious claim**: a named supplier caused a food-safety or
quality problem. So it always carries the evidence against it and the
competing candidates, and does nothing until a named person approves it.

| | |
|---|---|
| Producer | `root-cause` |
| Consumer | `supplier-sourcing` (Chain 5, `incident-to-alternate-supplier`) |
| Stored as | `report-output/records/supplier-caused-flag/<venue_id>_<incident_ref>.yaml`. A re-run overwrites it |

## When it exists at all

`root-cause` emits a flag only when **both** hold: the top-ranked candidate
chain runs through purchased goods (the delivery, the batch, the packaging,
the supplier's transport), and it is **not tied** with a candidate that does
not. A tie is reported with the test that would separate the two, and no flag
is written until that test has run.

## The determination

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `flag_ref` | string | Required | `<venue_id>_<incident_ref>`; `supplier-bid.md` cites it as `triggered_by.flag_ref` |
| `venue_id` / `venue_name` | string | Required | |
| `incident_ref` | string | Required | |
| `root_cause_ref` | string or null | Degrades | The corrective-action plan |
| `determination` | enum | Required | `supplier_caused`, `supplier_contributing` |
| `confidence` | enum | Required | `high`, `medium`, `low` |
| `is_leading_candidate` | boolean | Required | Must be `true` |
| `tied` | boolean | Required | Must be `false` |
| `competing_candidates` | list of strings | **Required** | Each with its standing, one line |
| `evidence_for` | list of strings | Required | Each citing its source |
| `evidence_against` | list of strings | **Required, may be empty** | |
| `recurrence` | enum | Degrades | As in `incident.md` |
| `prior_incidents_same_supplier` | integer or null | Degrades | Null: history not searchable |
| `guest_affected` | boolean or null | Required | True when suspect goods reached guests; null when `served_to_guests` was not checked |

## What was supplied, and by whom

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `supplier_id` / `supplier_name_verbatim` | string | Required | |
| `item_normalized` / `item_verbatim` | string | Required | As on the invoice line and as in stock |
| `stock_item_id` | string or null | Degrades | When known |
| `delivery_ref` | string or null | Degrades | Invoice or delivery-note number, verbatim |
| `delivered_at` | timestamp with zone or null | Degrades | |
| `batch_ref` | string or null | Degrades | Šarže or label, verbatim |
| `qty_affected` / `unit` | number or null / string | Degrades | |
| `item_spec` | string or null | **Required for sourcing** | What an alternative must supply, in words a supplier can quote: product, pack, unit, quality, delivery condition and the venue's rule behind it. *"Kuřecí prsní řízky chlazené, vakuově, balení 2 kg; při dodání max. +4 °C v jádře (HACCP plán v3, s. 7)"* |

## Chain 5 timestamps: three, not two

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `detected_at` | timestamp with zone | Required | Copied unchanged from the incident |
| `cause_determined_at` | timestamp with zone | **Required** | Stamped by `root-cause` when it raises this flag. The middle stamp, the only one that cannot be reconstructed |

**The third stamp, `sourcing_started_at`, is not on this contract on
purpose**: `supplier-sourcing` records it on its own sourcing record when the
first price request is drafted for release. The two segments are
investigation (`detected_at` → `cause_determined_at`) and hand-off
(`cause_determined_at` → `sourcing_started_at`, including the wait for
approval).

## Approval

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `approval_state` | enum | Required | `draft`, `approved`, `rejected` |
| `approved_by` | string | **Required to act** | A named person, asked: *"Kdo potvrzuje, že příčinou je dodavatel?"* |
| `approved_at` | timestamp with zone or null | Required to act | |

## What the consumer does

| Situation | What `supplier-sourcing` does |
|---|---|
| `approval_state` not `approved`, or `approved_by` is `not given` | **Blocks**; the flag is a finding that needs a named owner |
| `is_leading_candidate` false or `tied` true | **Blocks**: raised against its own rule |
| `item_spec` null | **Blocks** the price request and asks for the spec |
| `supplier_id`, or `evidence_against` as a field, absent | **Blocks** |
| `evidence_against` empty | Degrades: proceeds and says no contradicting evidence was found |
| `confidence` low or `determination` `supplier_contributing` | Degrades: labels the search as precautionary, not a response to a proven failure |
| `recurrence` `no_searchable_history` | Degrades: says so, never "first occurrence" |

On receipt, in order: check the gate; check single-supplier risk (the only
supplier of the item in `list_suppliers` and recent invoices is a finding); stamp `sourcing_started_at`; draft
requests, which a person releases. The complaint to the current supplier
(reklamace) is a separate draft from `incident-writeup`.
