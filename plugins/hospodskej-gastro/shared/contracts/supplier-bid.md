# supplier-bid

Two records from one sourcing event. **The supplier bid** is one supplier's
reply to a price request, read into the same shape as the mandated response
format, so a conforming reply fills every field and a non-conforming one shows
exactly where it fell short. **The selection record** is what the buyer
decided, written only after they said it, with who and when. Every value is
what the supplier stated, with where they stated it: a price per 6 kg carton
is not a price per kg on this record, and silence about deposits is not "no
deposits". Both records are internal; nothing on them goes to any supplier.

`contract_version: 1`

| | |
|---|---|
| Producer | `supplier-sourcing` (bid at ingest, selection record at the decision) |
| Consumers | `supplier-sourcing` (the comparison), `recipe-costing` (a chosen bid's price, labelled *nabídnuto, zatím nezaplaceno* until an invoice confirms it) |
| Key | Bid: `bid_ref`. Selection: `event_ref`. A re-run overwrites the same key (rule 9); a supplier's restated offer is a new `bid_ref` with `supersedes` |

## The supplier bid

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id`, `venue_name` | string | Required | Rule 7 |
| `event_ref` | string | Required | `SRC-<YYYY-MM-DD>-<komodita>`, e.g. `SRC-2026-12-20-kava` |
| `bid_ref` | string | Required | `<event_ref>/<supplier.key>/<n>`; `n` goes up with each restatement |
| `supersedes` | string or null | Optional | The `bid_ref` this one replaces |
| `supplier.name_verbatim` | string | Required | As the supplier wrote it |
| `supplier.key` | string | Required | Letters and digits, casefolded, legal form dropped (same rule as invoice-record) |
| `supplier.ico` | string or null | Degrades | Null: say the identity was not confirmed from the offer |
| `candidate_source` | enum | Required | `current_supplier`, `setup_list`, `user_named` |
| `is_incumbent` | boolean | Required | Supplies these items today |
| `received_at` | timestamp with zone or null | Required | From the e-mail header or file; null with the reason when nothing dates it |
| `received_via` | enum | Required | `email`, `pdf`, `spreadsheet`, `pasted`, `phone_note` (the buyer's own note of a call, labelled as such) |
| `source_ref` | string | Required | File and page, sheet and row, or e-mail subject and date |
| `ingested_at` | timestamp with zone | Required | |
| `currency` | string or null | Required | As stated. Null when not stated; never assumed |
| `items` | list | Required | One per item the request asked for, **including items the supplier did not price** |
| `items[].requested_item` | string | Required | The item as the request named it |
| `items[].offered_product_verbatim` | string or null | Required | Their product, brand, origin as written |
| `items[].pack_size`, `items[].pack_unit`, `items[].pack_verbatim` | number, string, string or null | Required | `6`, `kg`, `"karton 6 × 1 kg"` |
| `items[].price_per_pack` | money or null | Required | `{amount, currency, basis}`; `basis` `net` / `gross` / `not_stated` |
| `items[].price_per_base_unit` | money or null | Required | As stated. When only derived from the pack price, `derived: true` and it is never ranked as quoted |
| `items[].base_unit` | string | Required | kg, l or ks, from the request |
| `items[].as_quoted` | string | Required | The supplier's words for this item, verbatim |
| `items[].vat_rate_pct_as_stated` | number or null | Degrades | Never filled from memory |
| `items[].min_order_item` | string or null | Degrades | Verbatim |
| `items[].source_ref` | string | Required | |
| `min_order` | string or null | Degrades | Verbatim: *"min. 3 000 Kč bez DPH"* or *"5 kg"* |
| `delivery_days` | list of ISO weekdays or null | Degrades | With `delivery_days_verbatim` |
| `order_cutoff` | string or null | Degrades | `HH:MM` plus the day it applies to, with verbatim |
| `lead_time` | string or null | Degrades | Verbatim with its start event: *"do druhého dne, objednávka do 12:00"* |
| `delivery_fee` | money or null | Degrades | Per delivery, as stated. `0` only when the supplier wrote that delivery is free, quoted in `delivery_fee_verbatim` |
| `free_delivery_threshold` | money or null | Degrades | Per order, as stated |
| `payment_terms` | string or null | Degrades | Verbatim (splatnost) |
| `validity_until` | date or null | Degrades | A stated period is converted in code from `received_at` and shown both ways |
| `deposit_terms` | list or null | Degrades | `{packaging, amount, basis, return_terms_verbatim}`. Null = not stated, never "none" |
| `quality_commitments` | object | Degrades | `{delivery_temperature_verbatim, shelf_life_at_delivery_verbatim, other_verbatim}`, each null when not stated |
| `certificates` | list | Degrades | `{kind, number, issuer, claimed, document_seen}`. A BIO or origin claim without a number is `claimed: true, number: null` |
| `substitution_policy` | string or null | Degrades | Verbatim |
| `exceptions` | list of strings | Required | Every condition or exclusion the supplier wrote, verbatim. Empty list = none written |
| `conformance` | enum | Required | `conforming`, `non_conforming` |
| `fields_missing` | list of strings | Required | Every mandated field not supplied, by name. Empty only when `conforming` |
| `restatement_drafted_at` | timestamp with zone or null | Required | When a request to complete the offer was drafted |
| `restatement_sent_at` | date or null | Required | Only as the buyer stated it |
| `approval_state` | enum | Required | `draft` as read; `approved` once the buyer confirmed the reading; `rejected` if they discarded it |
| `approved_by`, `approved_at` | string, timestamp or null | Required | Asked, never inferred; `not given` otherwise |

## The selection record

Written once per decision, after the comparison was on screen and the buyer
said what they chose.

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `venue_id`, `venue_name` | string | Required | |
| `event_ref` | string | Required | |
| `decision` | enum | Required | See enums |
| `chosen` | list | Required for `switch`, `split` | `{bid_ref, supplier_name, items: [{requested_item, pack_verbatim, price_per_pack, price_per_base_unit, derived}], validity_until}` copied from the bid |
| `recommended_bid_refs` | list of strings | Required | What the skill recommended, so a decision against it stays visible. Empty when it made none |
| `follows_recommendation` | boolean | Required | Recorded as a fact, with no comment |
| `buyer_reason` | string or null | Optional | The buyer's words, verbatim. Never written for them |
| `decided_by` | string | Required | The name the buyer gave when asked; `not given` if they declined |
| `decided_at` | timestamp with zone | Required | When the decision was stated in this conversation, or the buyer's own date with the time marked unknown |
| `compared_bid_refs` | list of strings | Required | Every bid on screen at the decision |
| `not_responded` | list | Required | `{supplier_name, due_date, days_past_due}`; status `bez odpovědi`. Empty when all replied |
| `triggered_by` | object | Required | `{kind: supplier_caused_flag, flag_ref, evidence_against}` or `{kind: direct, request_verbatim}` |
| `order_placed` | boolean | Required | Always `false`. A selection is not an order |
| `hand_over` | list | Required | What the manager changes and where: add the supplier, its order days, cut-off and lead time, the items' supplier, in the Hospodskej app or the setup |
| `approval_state` | enum | Required | `approved` (the record exists only after a decision) |
| `approved_by`, `approved_at` | string, timestamp | Required | Same values as `decided_by`, `decided_at` |

## Enums

- `decision`: `switch` (these items move to a new supplier), `split` (part
  moves), `stay` (keep the current supplier), `rebid` (ask again, with a
  changed request).
- `conformance`: `conforming`, `non_conforming`.
- `certificates[].kind`: `bio`, `origin`, `veterinary`, `other`.

## For the comparison

| Situation | What it does |
|---|---|
| `price_per_base_unit` null and no pack price | *neoceněno*, not ranked for that item. Never 0 |
| `price_per_base_unit.derived: true` | Shown as *odvozeno z ceny balení*, ranked only together with other derived values, and said so |
| `delivery_fee` null | Weekly cost shown *bez dopravy (neuvedeno)*; not ranked against bids that state it |
| `deposit_terms` null | *zálohy neuvedeny*; never treated as none |
| `currency` differs or null | No conversion; not ranked against each other |
| `validity_until` before today | *nabídka propadla*: shown, not recommended until restated |
| `certificates[].claimed` without `number` | Shown as *uvedeno bez dokladu*; never meets a certificate requirement |
| A supplier with no bid | Its row reads *bez odpovědi* with the due date and days past it. Never "odmítl", never dropped |

## Worked example

Fictional suppliers. Bistro U Lípy asked "porovnej nabídky na kávu" for
espresso beans; about 6 kg a week, from its own invoices over the last 8
weeks.

```yaml
contract_version: 1
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
event_ref: SRC-2026-12-20-kava
bid_ref: SRC-2026-12-20-kava/pražírnaletná/1
supersedes: null
supplier: { name_verbatim: "Pražírna Letná s.r.o.", key: pražírnaletná, ico: "87654321" }
candidate_source: user_named
is_incumbent: false
received_at: 2026-12-22T10:14:00+01:00
received_via: email
source_ref: "e-mail \"RE: Poptávka káva - Bistro U Lípy\", 22. 12. 2026"
ingested_at: 2026-12-22T11:02:00+01:00
currency: CZK
items:
  - requested_item: "Káva zrnková, espresso"
    offered_product_verbatim: "Brazil Cerrado, pražení espresso"
    pack_size: 1
    pack_unit: kg
    pack_verbatim: "sáček 1 kg"
    price_per_pack: { amount: 520.00, currency: CZK, basis: net }
    price_per_base_unit: { amount: 520.00, currency: CZK, basis: net, derived: false }
    base_unit: kg
    as_quoted: "1 kg 520 Kč bez DPH"
    vat_rate_pct_as_stated: null
    min_order_item: null
    source_ref: "e-mail, tabulka ř. 1"
min_order: "5 kg"
delivery_days: [2, 5]
delivery_days_verbatim: "úterý a pátek"
order_cutoff: "12:00 den před dodáním"
lead_time: "následující den rozvozu"
delivery_fee: { amount: 150.00, currency: CZK, basis: net }
delivery_fee_verbatim: "doprava 150 Kč, nad 3 000 Kč zdarma"
free_delivery_threshold: { amount: 3000.00, currency: CZK, basis: net }
payment_terms: "14 dní"
validity_until: 2027-01-31
deposit_terms: []
quality_commitments: { delivery_temperature_verbatim: null, shelf_life_at_delivery_verbatim: "pražení max. 7 dní před dodáním", other_verbatim: null }
certificates: []
substitution_policy: "náhrada jen po domluvě"
exceptions: ["Ceny platí při odběru min. 5 kg měsíčně."]
conformance: conforming
fields_missing: []
restatement_drafted_at: null
restatement_sent_at: null
approval_state: approved
approved_by: "Tomáš Beneš"
approved_at: 2026-12-22T11:20:00+01:00
---
contract_version: 1
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
event_ref: SRC-2026-12-20-kava
bid_ref: SRC-2026-12-20-kava/kávovýdůmmorava/1
supersedes: null
supplier: { name_verbatim: "Kávový dům Morava", key: kávovýdůmmorava, ico: null }
candidate_source: setup_list
is_incumbent: false
received_at: 2026-12-23T16:40:00+01:00
received_via: pdf
source_ref: "nabidka-kava-morava.pdf, s. 1"
ingested_at: 2026-12-23T17:05:00+01:00
currency: CZK
items:
  - requested_item: "Káva zrnková, espresso"
    offered_product_verbatim: "Espresso blend BIO"
    pack_size: 6
    pack_unit: kg
    pack_verbatim: "karton 6 × 1 kg"
    price_per_pack: { amount: 2990.00, currency: CZK, basis: not_stated }
    price_per_base_unit: { amount: 498.33, currency: CZK, basis: not_stated, derived: true }
    base_unit: kg
    as_quoted: "karton 6 kg 2 990 Kč"
    vat_rate_pct_as_stated: null
    min_order_item: "1 karton"
    source_ref: "nabidka-kava-morava.pdf, s. 1, tabulka"
min_order: null
delivery_days: null
delivery_days_verbatim: "rozvoz po Praze 2× týdně"
order_cutoff: null
lead_time: null
delivery_fee: null
free_delivery_threshold: null
payment_terms: null
validity_until: null
deposit_terms: null
quality_commitments: { delivery_temperature_verbatim: null, shelf_life_at_delivery_verbatim: null, other_verbatim: null }
certificates:
  - { kind: bio, number: null, issuer: null, claimed: true, document_seen: false }
substitution_policy: null
exceptions: []
conformance: non_conforming
fields_missing:
  - "cena bez DPH, nebo s DPH (základ neuveden)"
  - "cena za kg (uvedena jen cena kartonu)"
  - "dny rozvozu (jen „2× týdně“)"
  - "uzávěrka objednávek a dodací lhůta"
  - "doprava, nebo práh dopravy zdarma"
  - "splatnost"
  - "platnost nabídky"
  - "zálohy na obaly"
  - "číslo BIO certifikátu a kontrolní organizace (BIO uvedeno)"
  - "IČO"
restatement_drafted_at: 2026-12-23T17:10:00+01:00
restatement_sent_at: null
approval_state: draft
approved_by: not given
approved_at: null
---
# the selection record
contract_version: 1
venue_id: bistro-u-lipy
venue_name: "Bistro U Lípy"
event_ref: SRC-2026-12-20-kava
decision: switch
chosen:
  - bid_ref: SRC-2026-12-20-kava/pražírnaletná/1
    supplier_name: "Pražírna Letná s.r.o."
    items:
      - { requested_item: "Káva zrnková, espresso", pack_verbatim: "sáček 1 kg", price_per_pack: { amount: 520.00, currency: CZK, basis: net }, price_per_base_unit: { amount: 520.00, currency: CZK, basis: net }, derived: false }
    validity_until: 2027-01-31
recommended_bid_refs: [SRC-2026-12-20-kava/pražírnaletná/1]
follows_recommendation: true
buyer_reason: "Rozváží v úterý a pátek, to nám sedí, a mají čerstvé pražení."
decided_by: "Tomáš Beneš"
decided_at: 2026-12-29T09:15:00+01:00
compared_bid_refs:
  - SRC-2026-12-20-kava/pražírnaletná/1
  - SRC-2026-12-20-kava/kávovýdůmmorava/1
not_responded:
  - { supplier_name: "Kafe Brno s.r.o.", due_date: 2026-12-23, days_past_due: 6 }
triggered_by: { kind: direct, request_verbatim: "porovnej nabídky na kávu" }
order_placed: false
hand_over:
  - "Hospodskej: přidat dodavatele Pražírna Letná (e-mail, objednací dny út a pá, uzávěrka 12:00 den předem, dodací lhůta 1 den)"
  - "Hospodskej: u položky Káva zrnková změnit dodavatele a velikost balení 1 kg"
  - "První objednávku připraví reorder; odešle ji manažer"
approval_state: approved
approved_by: "Tomáš Beneš"
approved_at: 2026-12-29T09:15:00+01:00
```

The Morava bid keeps `price_per_base_unit` at 498,33 Kč only as
`derived: true` with `basis: not_stated`: the comparison may show it, labelled
*odvozeno z ceny kartonu, základ DPH neuveden*, and does not rank it against
Pražírna Letná's quoted 520,00 Kč bez DPH until the restated offer arrives.
