# Event intake form

The one shape every event inquiry collapses into, however it arrived. It also
holds the state Chain 1 needs to pause for days and resume in a new chat, and
what the manager confirmed at each gate, so a later step never infers approval
from the conversation.

`contract_version: 1`

**Producer:** `event-inquiry-intake`. **Consumers:** `event-quote`,
`event-inquiry-to-quote` (Chain 1). The rules of [README.md](README.md) apply.

## Header

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id` / `venue_name` | string | Required | Rule 7. A group asking two venues of one owner is two forms |
| `inquiry_id` | string | Required | `POP-<YYYYMMDD received>-<NN>`, NN the next free number for that day across `## Otevřené poptávky` and `## Uzavřené poptávky` |
| `supersedes` | string or null | Optional | The `inquiry_id` this one revises. The older form becomes `superseded`; never two live forms for one event |
| `received_at` | timestamp with zone | Required | First message of this inquiry, Prague time |
| `channel` | enum | Required | See enums |
| `source_documents` | list | Required | Each: `doc_ref`, `kind` (`email_message`, `web_form`, `answer`, ...), `name_verbatim`, `received_at`, `parts` (messages or pages). Every attachment of one inquiry, in one form |
| `field_sources` | object | Required | Field name to a list of `source_ref` (`email:zprava-4`, `formular-web:Počet osob`, `brief.pdf:s2`). A consumer blocks any field without an entry |
| `guest` | object | Required | `organisation_verbatim`, `organisation_normalized` (null for a private person), `contact_name_verbatim`, `contact_role` as stated ("office manager", "nevěsta"), `reply_channel` as given, `decides_verbatim` (who signs off on the guest side, else null) |

## The event

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `event_date` | date or null | Degrades | Null goes on `never_stated` |
| `event_date_options` | list of dates | Optional | "pátek 22. nebo 29. 1." keeps both; neither is picked |
| `time_from` / `time_to` | local time with zone, or null | Degrades | `time_verbatim` kept. "Od 18 do konce" is `time_to: null` and a question |
| `headcount` | object | Required, values may be null | `min`, `max`, `uom: osob`, `verbatim`. One figure sets `min = max`, "cca 50" too. **A range is never averaged**: 40-50 stays 40 and 50 |
| `event_type` | enum or null | Degrades | Only when the words say so: "něco na zub a pití" is `other`. `event_type_verbatim` kept |
| `occasion_verbatim` | string or null | Optional | "firemní večírek", "svatba", "smuteční hostina" |
| `space_request_verbatim` | string or null | Degrades | "salonek", "celý podnik", "terasa" |
| `exclusive_hire` | boolean or null | Degrades | True only when stated ("uzavřená společnost", "jen pro nás") |
| `drinks_verbatim` | string or null | Degrades | "pivo a víno volně", "pití si platí sami" |
| `extras_requested` | list | Optional | Each: `item_verbatim`, `source_ref` (DJ, výzdoba, vlastní dort) |
| `budget` | object or null | Degrades | `amount_min`, `amount_max`, `currency: CZK`, `vat_basis` (`gross` / `net` / `unstated`), `per` (`person` / `total` / `unstated`), `includes_drinks` (true / false / null), `verbatim`. "Do 900 Kč na hlavu" is `unstated` and null: both are asked |
| `deadlines` | list | Degrades | Each: `what` (see enums), `date` or null, `verbatim`, `source_ref` |

## Guest groups and allergens

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `guest_groups` | list | Degrades | Each: `group_label` ("vegani", "děti do 10 let", "všichni"), `headcount` {`min`, `max`}, `dietary_verbatim`, `allergens_stated` (EU codes 1-14), `allergen_verbatim`, `source_ref` |
| `allergy_question_state` | enum | Required | `not_asked`, `asked`, `answered`. An empty `allergens_stated` means nothing unless this is `answered` |

**An allergen code is written only when the guest named the allergen
unambiguously.** "Bezlepková strava" is `dietary_verbatim`, code list empty,
and a question (coeliac disease or preference). "Alergie na ořechy" is
`allergen_verbatim: "ořechy"`, no code, and a question: peanuts (5) and tree
nuts (8) are different allergens. Vegan is a diet, not an allergen
declaration. Nothing is inferred, in either direction.

## Registers and questions

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `never_stated` | list | Required, may be empty | Each: `field`, `why_it_matters`, `question_no` |
| `stated_two_ways` | list | Required, may be empty | Each: `field`, `values_found` [{`value`, `source_ref`, `stated_at`}], `why_it_matters`, `question_no`. Never resolved to the later or the larger value |
| `open_questions` | object | Degrades | `email_text` word for word as drafted, replaced by the manager's version if they edited it before sending; `items` [{`no`, `fields`, `text`}] numbered exactly as in the email |
| `questions_sent_at` / `questions_sent_by` | timestamp with zone / string, or null | Required once G1 is passed | Set when the manager says they sent it. The stale clock starts here |
| `answers_received` | list | Optional | Each: `received_at`, `source_ref`, `answers` (question numbers), `fields_changed`. Answers revise this form; they never open a new one |

## Capacity, comparables and the recommendation

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `capacity_check` | object | Degrades | Keys `seated`, `standing`, `kitchen`, `staff_on_date`, `conflicts`, `regular_trade`. Each: `result` (`fits` / `tight` / `exceeds` / `unknown`), `stated_need`, `venue_limit`, `evidence` (setup line, or the tool call with its dates), `checked_at` |
| `hard_stop` | boolean | Required | True only when a limit is exceeded on **stated** facts: `headcount.min` above seated capacity for a `sit_down`, the date taken by an exclusive akce, the venue closed that day per setup. Never true from a missing field |
| `comparables` | list | Degrades | Each: `ref`, `event_date`, `headcount_actual`, `event_type`, `revenue_net`, `actual_cost_net` {`food`, `drinks`, `staff`, `extras`}, `cost_basis`, `age_months`, `differences`, `source_ref`. Actual cost from invoices, attendance hours and the evening's bills from a POS export, never list prices |
| `recommendation` | enum or null | Degrades | `take`, `decline`, `take_with_changes` (with `changes_proposed`). **Never a decision.** Null means it could not be scored at all |
| `recommendation_provisional` | boolean | Required | True while any question is open. The recommendation still exists |
| `recommendation_reasoning` | list of strings | Required when `recommendation` is set | Includes, in words, every check that could not run |
| `would_change_recommendation` | list | Required when provisional | Each: `question_no`, `if_answer`, `recommendation_becomes` |
| `decision` | enum or null | Required, null until ruled | `take` or `decline`. Written only on the manager's word |
| `approval_state` | enum | Required | Rule 8. `draft` (no ruling), `approved` (the manager ruled; `decision` says which way), `rejected` (the manager rejected the extraction itself; redo it). The producer always emits `draft` |
| `approved_by` / `approved_at` | string / timestamp with zone | Required when not `draft` | Asked, never inferred; else `not given` |
| `decision_basis` | object | Required when `approved` | The recommendation and registers exactly as shown when the manager ruled |
| `decision_reset` | string or null | Degrades | Set when an answer changed the recommendation after a ruling. `approval_state` returns to `draft` and G2 is asked again |

## State and gates

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `inquiry_state` | enum | Required | `open`, `stale`, `superseded`, `closed`. The producer writes the first three; `closed` only on the manager's word |
| `stale_after` | date | Required | `questions_sent_at` (else `received_at`, and it says so) plus `event_stale_days`, else the setup's interval, else 5 days labelled as the default |
| `stale_since` | timestamp with zone | Required when `stale` | Stale is visibility, never a status change toward decline |
| `closed_reason` / `closed_by` / `closed_at` | enum / string / timestamp | Required when `closed` | See enums |
| `paused_at_step` | integer or null | Required | The Chain 1 step it waits at; null while running |
| `waiting_on` | string or null | Required when paused | "host: odpovědi na otázky 1 a 3", "manažer: brána G2" |
| `gates_passed` | list | Required, may be empty | Each: `gate` (`G1`-`G4`), `by`, `at`, `covers` (what exactly was shown) |
| `g3_confirmation` | object or null | Required before `event-quote` prices | `menu` [{`dish_verbatim`, `recipe_cost_ref`, `portions_per_person`}], `headcount_priced` (list of numbers), `allergen_handling` (per guest group, in words), `drinks_basis` (`per_person` / `consumption`), `state` (`draft` / `confirmed`), `confirmed_by`, `confirmed_at`, `shown_ref` |
| `offer_ref` | string or null | Optional | The released offer's file and version, after G4 |

## Enums

- `channel`: `email`, `web_form`, `phone_note`, `chat_screenshot`, `pdf_brief`, `walk_in_note`, `other`
- `event_type`: `raut`, `sit_down`, `finger_food`, `drinks_package`, `mixed`, `other`
- `deadlines.what`: `reply_by`, `offer_by`, `final_headcount_by`, `menu_choice_by`, `deposit_by`, `other`
- `closed_reason`: `offer_accepted`, `guest_withdrew`, `venue_declined`, `event_date_passed`, `other`

## Where a paused inquiry lives

The form is saved beside the venue setup: as a file of the setup artifact when
the setup is an artifact page, else `poptavky/<inquiry_id>.intake.yaml` in the
working folder. One line per open inquiry goes under `## Otevřené poptávky` in
the venue setup, pipe-separated, in this order:

```
- POP-20261217-01 | Projekce Vltava s.r.o., firemní večírek | akce 2027-01-23 | soubor: poptavky/POP-20261217-01.intake.yaml | paused_at_step: 4 | waiting_on: host: odpovědi na otázky 1-4 | stale_after: 2026-12-23 | decision: draft
```

The line never carries a contact name, email, phone, price or budget: the
setup page may be shared. A private person appears by occasion only
("soukromá oslava 50. narozenin"). On close, the line moves to
`## Uzavřené poptávky` with the date and `closed_reason`.

## Consumer rules

- `event-quote` blocks on: `approval_state` not `approved` with `decision: take`
  (unless the manager says in the run to quote anyway, recorded on the internal
  sheet), `g3_confirmation.state` not `confirmed`, `inquiry_state: superseded`
  (quote the newer form), and any priced field without a `field_sources` entry.
- `stale` never blocks and never means declined: quote with the open questions
  as stated assumptions, or do not quote. The manager decides.
- A `stated_two_ways` entry on a priced field (headcount, time, drinks) is
  priced at each value found, side by side, never at one silently.
