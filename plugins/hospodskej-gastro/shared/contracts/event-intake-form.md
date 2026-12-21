# Event intake form

The one shape every event inquiry collapses into, however it arrived: an email
thread where the real requirement sits four messages down, a web form, a note
from a phone call, a WhatsApp screenshot or a company PDF brief. It carries
every extracted field with where it came from, keeps "never stated" apart from
"stated two ways", holds the questions back to the guest word for word, the
capacity check, the provisional take / decline, and the state Chain 1 needs to
pause for days and resume in a new chat. It is also the record of what the
manager confirmed at each gate, so a later step never has to infer approval
from the conversation.

`contract_version: 1`

**Producer:** `event-inquiry-intake`. **Consumers:** `event-quote`,
`event-inquiry-to-quote` (Chain 1). Rules 1-10 of [README.md](README.md) apply.

## Header

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id` / `venue_name` | string | Required | Rule 7. A group asking two venues of one owner is two forms |
| `inquiry_id` | string | Required | `POP-<YYYYMMDD received>-<NN>`, NN the next free number for that day across `## Otevřené poptávky` and `## Uzavřené poptávky` |
| `supersedes` | string or null | Optional | The `inquiry_id` this one revises. The older form becomes `superseded`; never two live forms for one event |
| `received_at` | timestamp with zone | Required | First message of this inquiry, Prague time |
| `channel` | enum | Required | See enums |
| `source_documents` | list | Required | Each: `doc_ref`, `kind`, `name_verbatim`, `received_at`, `parts` (messages or pages). Every attachment of one inquiry is listed here, in one form |
| `field_sources` | object | Required | Field name to a list of `source_ref` (`email:zprava-4`, `formular:Počet osob`, `telefon:radek-3`, `whatsapp-1.jpg`, `brief.pdf:s2`). A consumer blocks any field without an entry |
| `guest` | object | Required | `organisation_verbatim`, `organisation_normalized` (null for a private person), `contact_name_verbatim`, `contact_role` as stated ("office manager", "nevěsta", "HR"), `reply_channel` as given, `decides_verbatim` (who signs off on the guest side, else null) |

## The event

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `event_date` | date or null | Degrades | Null goes on `never_stated` |
| `event_date_options` | list of dates | Optional | "pátek 22. nebo 29. 1." keeps both; neither is picked |
| `time_from` / `time_to` | local time with zone, or null | Degrades | `time_verbatim` kept. "Od 18 do konce" is `time_to: null` and a question |
| `headcount` | object | Required, values may be null | `min`, `max`, `uom: osob`, `verbatim`. One figure sets `min = max`. **A range is never averaged**: 40-50 stays 40 and 50 |
| `event_type` | enum or null | Degrades | See enums. `event_type_verbatim` kept |
| `occasion_verbatim` | string or null | Optional | "firemní večírek", "svatba", "smuteční hostina", "padesátiny" |
| `space_request_verbatim` | string or null | Degrades | "salonek", "celý podnik", "terasa" |
| `exclusive_hire` | boolean or null | Degrades | True only when stated ("uzavřená společnost", "jen pro nás") |
| `drinks_verbatim` | string or null | Degrades | "pivo a víno volně", "welcome drink", "pití si platí sami" |
| `extras_requested` | list | Optional | Each: `item_verbatim`, `source_ref` (DJ, výzdoba, projektor, vlastní dort) |
| `budget` | object or null | Degrades | `amount_min`, `amount_max`, `currency: CZK`, `vat_basis` (`gross` / `net` / `unstated`), `per` (`person` / `total` / `unstated`), `includes_drinks` (true / false / null), `verbatim` |
| `deadlines` | list | Degrades | Each: `what` (see enums), `date` or null, `verbatim`, `source_ref` |

## Guest groups and allergens

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `guest_groups` | list | Degrades | Each: `group_label` ("vegani", "děti do 10 let", "všichni"), `headcount` {`min`, `max`}, `dietary_verbatim`, `allergens_stated` (EU codes 1-14), `allergen_verbatim`, `source_ref` |
| `allergy_question_state` | enum | Required | `not_asked`, `asked`, `answered`. An empty `allergens_stated` means nothing unless this is `answered` |

**An allergen code is written only when the guest named the allergen
unambiguously.** "Bezlepková strava" is `dietary_verbatim`, code list empty,
and a question (coeliac disease or preference). "Alergie na ořechy" is
`allergen_verbatim: "ořechy"`, no code, and a question, because peanuts (5)
and tree nuts (8) are different allergens. Vegan is a diet, not an allergen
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
| `comparables` | list | Degrades | Each: `ref`, `event_date`, `headcount_actual`, `event_type`, `revenue_net`, `actual_cost_net` {`food`, `drinks`, `staff`, `extras`}, `cost_basis`, `age_months`, `differences`, `source_ref`. Actual cost from invoices, attendance hours and the evening's bills from a POS export (the connector has only revenue summaries), never list prices |
| `recommendation` | enum or null | Degrades | `take`, `decline`, `take_with_changes` (with `changes_proposed`: another date, raut instead of sit-down, a smaller room). **Never a decision.** Null means it could not be scored at all |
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
| `stale_after` | date | Required | `questions_sent_at` (else `received_at`, and it says so) plus `GASTRO_EVENT_STALE_DAYS`, else 5 days labelled as the default |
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

## Worked example

```yaml
contract_version: 1
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
inquiry_id: POP-20261217-01
supersedes: null
received_at: 2026-12-17T09:42:00+01:00
channel: email
source_documents:
  - { doc_ref: "email:zprava-1", kind: email_message, name_verbatim: "Poptávka - večírek", received_at: 2026-12-17T09:42:00+01:00, parts: 1 }
  - { doc_ref: "email:zprava-4", kind: email_message, name_verbatim: "RE: RE: RE: Poptávka - večírek", received_at: 2026-12-17T14:05:00+01:00, parts: 1 }
  - { doc_ref: "formular-web", kind: web_form, name_verbatim: "Rezervace akce (web)", received_at: 2026-12-16T21:10:00+01:00, parts: 1 }
field_sources:
  guest: ["email:zprava-1"]
  event_date: ["email:zprava-4"]
  headcount: ["email:zprava-4", "formular-web:Počet osob"]
  event_type: ["email:zprava-4"]
  budget: ["email:zprava-4"]
  guest_groups: ["email:zprava-4"]
guest:
  organisation_verbatim: "Projekce Vltava s.r.o."
  organisation_normalized: projekce-vltava
  contact_name_verbatim: "Jana Králová"
  contact_role: "office manager"
  reply_channel: "kralova@projekce-vltava.example"
  decides_verbatim: "jednatel"
event_date: 2027-01-23
time_from: "18:00+01:00"
time_to: null
time_verbatim: "od šesti do konce"
headcount: { min: 40, max: 50, uom: osob, verbatim: "40 až 50 lidí" }
event_type: raut
event_type_verbatim: "raut, nic formálního"
space_request_verbatim: "salonek, pokud se vejdeme"
exclusive_hire: null
drinks_verbatim: "pivo a víno, něco nealko"
budget: { amount_min: null, amount_max: 900, currency: CZK, vat_basis: unstated, per: person, includes_drinks: true, verbatim: "do 900 Kč na hlavu i s pitím" }
deadlines:
  - { what: offer_by, date: 2027-01-08, verbatim: "nabídku bychom potřebovali do 8. 1.", source_ref: "email:zprava-4" }
guest_groups:
  - { group_label: "vegani", headcount: { min: 2, max: 2 }, dietary_verbatim: "dva vegani", allergens_stated: [], allergen_verbatim: null, source_ref: "email:zprava-4" }
  - { group_label: "bez lepku", headcount: { min: 1, max: 1 }, dietary_verbatim: "jedna kolegyně nejí lepek", allergens_stated: [], allergen_verbatim: null, source_ref: "email:zprava-4" }
allergy_question_state: not_asked
never_stated:
  - { field: time_to, why_it_matters: "délka obsluhy a hodiny personálu", question_no: 3 }
  - { field: allergy_question_state, why_it_matters: "alergeny se nikdy nedomýšlí", question_no: 2 }
stated_two_ways:
  - field: headcount
    values_found:
      - { value: "40-50", source_ref: "email:zprava-4", stated_at: 2026-12-17T14:05:00+01:00 }
      - { value: "60", source_ref: "formular-web:Počet osob", stated_at: 2026-12-16T21:10:00+01:00 }
    why_it_matters: "salonek má 45 míst; 60 osob jde jen ve velkém sále"
    question_no: 1
open_questions:
  email_text: "Dobrý den, paní Králová, ... (celý text, slovo od slova)"
  items:
    - { no: 1, fields: [headcount], text: "S jakým počtem hostů máme počítat?" }
    - { no: 2, fields: [allergy_question_state, guest_groups], text: "Má někdo alergii nebo intoleranci? Je bezlepková strava kvůli celiakii?" }
    - { no: 3, fields: [time_to], text: "Do kolika hodin plánujete akci?" }
    - { no: 4, fields: [budget], text: "Je částka 900 Kč včetně DPH?" }
questions_sent_at: 2026-12-18T10:15:00+01:00
questions_sent_by: "Petr Lípa"
answers_received: []
capacity_check:
  seated: { result: tight, stated_need: "40-50", venue_limit: "salonek 45 míst", evidence: "Nastavení podniku: Bistro U Lípy, ## Prostory", checked_at: 2026-12-17T15:00:00+01:00 }
  standing: { result: fits, stated_need: "40-50", venue_limit: "salonek 60 ve stoje", evidence: "Nastavení podniku, ## Prostory", checked_at: 2026-12-17T15:00:00+01:00 }
  kitchen: { result: unknown, stated_need: "raut 40-50", venue_limit: null, evidence: "kapacita kuchyně v nastavení chybí", checked_at: 2026-12-17T15:00:00+01:00 }
  staff_on_date: { result: unknown, stated_need: null, venue_limit: null, evidence: "list_shifts 2027-01-23: rozpis směn ještě není", checked_at: 2026-12-17T15:00:00+01:00 }
  conflicts: { result: fits, stated_need: null, venue_limit: null, evidence: "list_events 2027-01-23: žádná akce", checked_at: 2026-12-17T15:00:00+01:00 }
  regular_trade: { result: fits, stated_need: "salonek, ne celý podnik", venue_limit: null, evidence: "salonek se běžně neobsazuje", checked_at: 2026-12-17T15:00:00+01:00 }
hard_stop: false
comparables:
  - ref: "nabidky/nabidka-akce-2025-11-14-v2.docx"
    event_date: 2025-11-14
    headcount_actual: 48
    event_type: raut
    revenue_net: { value: 31680.00, currency: CZK, vat_basis: net }
    actual_cost_net: { food: 9120.00, drinks: 5410.00, staff: 6300.00, extras: 0.00, currency: CZK, vat_basis: net }
    cost_basis: "faktury 2025-11-12 až 14, docházka 14. 11., účty z pokladny stůl S1"
    age_months: 13
    differences: "o rok starší ceny surovin; bez veganů"
    source_ref: "data-consolidate 2026-12-17, okno 2025-11-14"
recommendation: take
recommendation_provisional: true
recommendation_reasoning:
  - "Raut pro 40-50 osob se do salonku vejde ve stoje; podobná akce 11/2025 vydělala."
  - "Kapacitu kuchyně a rozpis směn nešlo ověřit (v nastavení chybí, rozpis ještě není)."
would_change_recommendation:
  - { question_no: 1, if_answer: "60 osob", recommendation_becomes: "take_with_changes: velký sál, ale v sobotu večer vytlačí běžné hosty" }
  - { question_no: 4, if_answer: "900 Kč s DPH včetně pití", recommendation_becomes: "decline at this budget, unless the drinks package is limited" }
decision: null
approval_state: draft
approved_by: not given
approved_at: null
decision_basis: null
decision_reset: null
inquiry_state: open
stale_after: 2026-12-23
stale_since: null
paused_at_step: 4
waiting_on: "host: odpovědi na otázky 1-4; manažer: brána G2"
gates_passed:
  - { gate: G1, by: "Petr Lípa", at: 2026-12-18T10:15:00+01:00, covers: "e-mail s otázkami 1-4, jak byl ukázán" }
g3_confirmation: null
offer_ref: null
```

## Consumer rules

- `event-quote` blocks on: `approval_state` not `approved` with `decision: take`
  (unless the manager says in the run to quote anyway, recorded on the internal
  sheet), `g3_confirmation.state` not `confirmed`, `inquiry_state: superseded`
  (quote the newer form), and any priced field without a `field_sources` entry.
- `stale` never blocks and never means declined: quote with the open questions
  as stated assumptions, or do not quote. The manager decides.
- A `stated_two_ways` entry on a priced field is priced at each value found,
  never at one silently.
