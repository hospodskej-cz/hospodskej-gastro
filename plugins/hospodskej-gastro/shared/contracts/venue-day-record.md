# Contract: venue day record

One row per venue per business day: the morning report's figures, gaps,
exceptions and proposals, stored so the next run can compare against stored
history instead of an earlier page, and so the "<Venue>: Provozní přehled"
dashboard can draw its trend. A scheduled run starts in a fresh session and
remembers nothing; this record is that memory. **A day with `data_complete:
false` is a gap in the trend, never a low day, and every missing metric is
`null`, never 0.**

`contract_version: 1`

**Producer:** `morning-report` (alone, or as Step 3 of `morning-venue-pulse`).
**Consumers:** `morning-venue-pulse` (dashboard rows and trend), the next
`morning-report` run (same-weekday comparison).
**Stored as:** the dashboard's data store, else
`report-output/records/<venue_id>_<YYYY-MM-DD>.json` (Chain 3:
`pulse-output/records/`). Keyed by `record_key`; **a re-run overwrites**
(rule 9). The producer writes every field at emit time.

## Identification and completeness

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `record_key` | string | Required | `<venue_id>_<YYYY-MM-DD>` of the business day |
| `venue_id` | string | Required | Normalised (rule 7) |
| `venue_name_verbatim` | string | Required | |
| `business_day` | date | Required | Under the venue's boundary, not the run's calendar day |
| `day_boundary` | string | Required | e.g. `"den končí ve 04:00"` |
| `run_timestamp` | timestamp with zone | Required | When this record was computed |
| `data_as_of` | timestamp with zone or null | Required | Newest source timestamp the figures rest on; null only if nothing was read |
| `written_by` | enum `morning-report` / `morning-venue-pulse` | Required | |
| `provisional` | boolean | Required | `true` for an unattended run |
| `closed_day` | boolean | Required | Closed by opening hours: metrics null, `data_complete` true |
| `data_complete` | boolean | Required | True only when every source the setup expects covers the whole business day |
| `gaps` | list of strings (Czech) | Required | Each missing, stale or partial source, named. Empty only when `data_complete` is true |
| `sources` | list of `{source, kind, as_of, coverage}` | Required | `kind`: `connector` / `file`; `coverage` e.g. `"2 ze 2 pokladen"` (rule 6) |

## Safety

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `safety_lines` | list of `{kind, text_cs, source}` | Required | `kind`: `temperature` / `incident` / `outage` / `other`. Empty list means none found, not none checked |
| `temperature_source` | enum `present` / `absent` | Required | `absent` is shown as *"teploty: bez zdroje, nekontrolováno"* |

## Revenue and comparison

All money in CZK; the VAT basis is in the field name (rule 5).

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `revenue_gross` | number or null | Degrades | Kč s DPH, as the till shows |
| `revenue_net` | number or null | Degrades | Kč bez DPH |
| `net_basis` | enum `exact` / `estimated` or null | Degrades | `estimated` = gross × the window's net/gross ratio |
| `bills` | integer or null | Degrades | |
| `covers` | integer or null | Degrades | Null when the POS records no guest counts; never replaced by bills |
| `avg_spend_per_cover_net` | number or null | Degrades | |
| `avg_bill` | `{value, vat_basis}` or null | Degrades | |
| `forecast_revenue` | `{value, vat_basis}` or null | Degrades | `vat_basis` null when the source does not say: then no deviation |
| `forecast_deviation_pct` | number or null | Degrades | |
| `same_weekday` | `{date, revenue_gross, source, comparable, note_cs}` or null | Degrades | `source`: `day_record` / `source_system`; `comparable` false for a holiday, event or closed day |
| `same_weekday_deviation_pct` | number or null | Degrades | Null when not comparable |

## Labour and cost

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `labour_hours` | number (h) or null | Degrades | |
| `labour_hours_basis` | enum `worked` / `planned` or null | Degrades | `planned` is labelled on every figure built on it |
| `revenue_per_labour_hour_net` | number or null | Degrades | |
| `labour_cost` | number or null | Degrades | Hours × loaded rate; null without a rate |
| `labour_pct` | number or null | Degrades | Against net revenue |
| `rate_source` | enum `env_variable` / `setup_confirmed` / `placeholder` / `unset` | Required | Never the rate value |
| `food_cost_pct_theoretical` | number or null | Degrades | |
| `food_cost_coverage_pct` | number or null | Degrades | Share of food net revenue with a recipe; required whenever the food cost is non-null |
| `beverage_cost_pct_theoretical` | number or null | Degrades | |
| `beverage_cost_coverage_pct` | number or null | Degrades | |

## Voids, discounts, losses

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `voids` | `{count, value_gross, after_payment_count}` or null | Degrades | Null = not measured. Shift level, never a person |
| `discounts` | `{count, value_gross}` or null | Degrades | |
| `write_offs` | `{cost_net, unpriced_count, records_present}` or null | Degrades | `cost_net` labelled *"odhad"*; `records_present: false` is a finding, not 0 Kč |
| `outages` | list of `{station_cs, duration_min, cost, rate_source}` | Degrades | `cost` null without `GASTRO_OUTAGE_COST_PER_HOUR`: shown as *"neznámo"* |
| `stock_variance_ref` | string or null | Optional | `record_key` of a stock-variance-record |

## Closing, exceptions, decisions

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `closing_state` | enum, as `state` in `closing-record.md` | Required | `missing` is never written as a 0 Kč difference |
| `closing_difference` | number or null | Degrades | |
| `closing_remainder` | number or null | Degrades | |
| `closing_record_ref` | string or null | Degrades | |
| `exceptions` | list of `{kind, text_cs, consequence_cs}` | Required | No person named |
| `moves` | list of `{kind, text_cs, not_checked_cs, approval_state}` | Optional | `kind`: `shift` / `prep` / `dish_off` / `dish_push` / `order_now`; `approval_state` `provisional` in unattended runs |
| `decisions_waiting` | list of strings (Czech) | Required | Empty list is shown as *"Dnes nic k rozhodnutí."* |
| `approval_state` | enum `draft` / `approved` / `rejected` | Required | A computed report is `draft` |
| `approved_by` | string | Required | `not given` unless asked |
| `approved_at` | timestamp with zone or null | Optional | |

## Worked example

```yaml
contract_version: 1
record_key: bistro-u-lipy_2026-12-18
venue_id: bistro-u-lipy
venue_name_verbatim: "Bistro U Lípy"
business_day: 2026-12-18
day_boundary: "den končí ve 04:00"
run_timestamp: 2026-12-19T06:30:00+01:00
data_as_of: 2026-12-18T23:58:00+01:00
written_by: morning-venue-pulse
provisional: true
closed_day: false
data_complete: true
gaps: []
sources:
  - { source: hospodskej_pokladna, kind: connector, as_of: 2026-12-18T23:51:00+01:00, coverage: "1 z 1 pokladny" }
  - { source: hospodskej_uzaverka, kind: connector, as_of: 2026-12-18T23:58:00+01:00, coverage: "1 uzávěrka" }
  - { source: dochazka_export, kind: file, as_of: 2026-12-19T00:20:00+01:00, coverage: "celý den" }
safety_lines: []
temperature_source: absent
revenue_gross: 52140.00
revenue_net: 45318.60
net_basis: exact
bills: 96
covers: 118
avg_spend_per_cover_net: 384.06
avg_bill: { value: 543.13, vat_basis: gross }
forecast_revenue: { value: 47000.00, vat_basis: gross }
forecast_deviation_pct: 10.9
same_weekday: { date: 2026-12-11, revenue_gross: 49880.00, source: day_record, comparable: true, note_cs: null }
same_weekday_deviation_pct: 4.5
labour_hours: 58.5
labour_hours_basis: worked
revenue_per_labour_hour_net: 774.68
labour_cost: null
labour_pct: null
rate_source: unset
food_cost_pct_theoretical: 31.2
food_cost_coverage_pct: 86.0
beverage_cost_pct_theoretical: 22.4
beverage_cost_coverage_pct: 71.0
voids: { count: 6, value_gross: 1486.00, after_payment_count: 3 }
discounts: { count: 4, value_gross: 520.00 }
write_offs: { cost_net: 1860.00, unpriced_count: 2, records_present: true }
outages: []
stock_variance_ref: null
closing_state: filed_decomposed
closing_difference: -2240.00
closing_remainder: -40.00
closing_record_ref: bistro-u-lipy_2026-12-18
exceptions:
  - { kind: voids_after_payment, text_cs: "Storna po zaplacení: 3 účty za 1 120 Kč, obvykle nejvýš 1.",
      consequence_cs: "Projít s vedoucím směny; kdo stornoval, z pokladny poznat nelze." }
  - { kind: low_stock, text_cs: "Losos: zásoba na 14 porcí, předpověď na dnes 22.",
      consequence_cs: "Bez objednávky do 10:00 dojde kolem 20:00." }
moves:
  - { kind: order_now, text_cs: "Objednat losos do 10:00 u stálého dodavatele.",
      not_checked_cs: "dnešní cena, minimální objednávka, náhradní jídlo a jeho alergeny", approval_state: provisional }
decisions_waiting: ["Potvrdit uzávěrku 18. 12. s poznámkou", "Objednávka lososa (návrh)"]
approval_state: draft
approved_by: not given
approved_at: null
```

A run at 01:10 the next night, before the closing was filed. A re-run at
07:00 overwrites it:

```yaml
contract_version: 1
record_key: bistro-u-lipy_2026-12-19
venue_id: bistro-u-lipy
venue_name_verbatim: "Bistro U Lípy"
business_day: 2026-12-19
day_boundary: "den končí ve 04:00"
run_timestamp: 2026-12-20T01:10:00+01:00
data_as_of: 2026-12-20T00:52:00+01:00
written_by: morning-venue-pulse
provisional: true
closed_day: false
data_complete: false
gaps: ["uzávěrka chybí (běh před odevzdáním)", "tržba bez DPH a storna zatím nepřepočítané", "docházka za 19. 12. nedorazila, hodiny z plánu"]
sources:
  - { source: hospodskej_pokladna, kind: connector, as_of: 2026-12-20T00:52:00+01:00, coverage: "1 z 1 pokladny" }
safety_lines: []
temperature_source: absent
revenue_gross: 41280.00
revenue_net: null
net_basis: null
bills: 81
covers: null
avg_spend_per_cover_net: null
avg_bill: { value: 509.63, vat_basis: gross }
forecast_revenue: { value: 44000.00, vat_basis: gross }
forecast_deviation_pct: -6.2
same_weekday: { date: 2026-12-12, revenue_gross: 63900.00, source: day_record, comparable: false, note_cs: "12. 12. soukromá akce, zavřeno pro veřejnost" }
same_weekday_deviation_pct: null
labour_hours: 52.0
labour_hours_basis: planned
revenue_per_labour_hour_net: null
labour_cost: null
labour_pct: null
rate_source: unset
food_cost_pct_theoretical: null
food_cost_coverage_pct: null
beverage_cost_pct_theoretical: null
beverage_cost_coverage_pct: null
voids: null
discounts: null
write_offs: null
outages: []
stock_variance_ref: null
closing_state: missing
closing_difference: null
closing_remainder: null
closing_record_ref: bistro-u-lipy_2026-12-19
exceptions:
  - { kind: closing_missing, text_cs: "Uzávěrka za 19. 12. zatím chybí.", consequence_cs: "Kasa neověřena; ranní běh to doplní." }
moves: []
decisions_waiting: []
approval_state: draft
approved_by: not given
approved_at: null
```
