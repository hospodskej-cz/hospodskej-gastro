# Contract: closing record

The result of reconciling one venue's closing for one business day: whether a
closing exists, the expected-cash equation term by term, the difference and
its decomposition into concrete items with evidence, the remainder with its
size, the context (closer's explanation, manager's notes) and the corrections
handed over. It exists so that the morning report never re-derives a closing
from memory and never turns a missing closing into "rozdíl 0 Kč". It carries
no employee names: operations are identified by kind, time and amount.

`contract_version: 1`

**Producer:** `daily-closing` (full mode, or check mode inside Chain 3).
**Consumers:** `morning-report`, `morning-venue-pulse`.
**Stored as:** `report-output/records/closing-<venue_id>-<YYYY-MM-DD>.json`
(Chain 3: `pulse-output/records/`), keyed so a re-run overwrites.

## Record

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `contract_version` | integer | Required | `1` |
| `record_key` | string | Required | `<venue_id>_<YYYY-MM-DD>` |
| `venue_id` | string | Required | Normalised, e.g. `bistro-u-lipy` (rule 7) |
| `venue_name_verbatim` | string | Required | As the setup or connector writes it |
| `business_date` | date | Required | The venue's business day, not the calendar day |
| `day_boundary` | string | Required | e.g. `"den končí ve 04:00"` or `"okno uzávěrky"` |
| `mode` | enum `full` / `check` | Required | Check mode: no questions, no slip, no corrections |
| `run_timestamp` | timestamp with zone | Required | Rule 4 |
| `state` | enum, below | Required | The one-word answer the morning report quotes |
| `sources` | list of `{source, kind, as_of, coverage}` | Required | `kind`: `connector` / `file`; `as_of` with zone; `coverage` e.g. `"2 ze 2 pokladen"`. Empty list only if nothing was read |
| `closings` | list of closing objects | Required | Empty when `state` is `missing` or `not_checked` |
| `uncovered_days` | list of `{date, kind, pos_revenue_gross}` | Degrades | `kind`: `gap` / `open_tail`. Revenue `null` when unknown, never 0 |
| `pattern_note_cs` | string or null | Optional | Shift or window level only, never a person; ends with the in-person review line |
| `corrections_handed_over` | list of `{what_cs, where_in_app_cs, effect_cs}` | Optional | Never applied by the plugin |
| `approval_state` | enum `draft` / `approved` / `rejected` | Required | The breakdown as an analysis; `draft` until the manager says it is right |
| `approved_by` | string | Required | Asked, never inferred; else `not given` |
| `approved_at` | timestamp with zone or null | Optional | |

## Closing object

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `closing_id_verbatim` | string | Required | Hospodskej id, or the POS print number |
| `closing_id_normalized` | string | Required | For joining |
| `window_start` | timestamp with zone or null | Degrades | Null for a legacy closing that has only an end |
| `window_end` | timestamp with zone | Required | The cut (the cash count), not the upload time |
| `currency` | string | Required | `CZK` |
| `revenue_gross` | number or null | Degrades | Kč s DPH, as the till shows. Null when the POS could not supply it |
| `payments` | map method → `{amount, state}` | Degrades | Methods `card`, `qr`, `meal_vouchers`, `bank_transfer`, `other`; gross; `state`: `entered` / `not_entered` / `not_configured`. `not_configured` carries `amount: null`, never 0 |
| `cash_sales` | number or null | Degrades | Revenue minus every entered method |
| `opening_base` | number or null | Degrades | Kč |
| `opening_base_source` | enum `previous_closing` / `morning_count` / `venue_setting` / `none` | Required | |
| `payouts` | `{advances, purchases, other}` | Degrades | Kč; pending and approved only |
| `deposits` | number | Degrades | Kč |
| `write_off_deduction` | `{amount, percent}` or null | Optional | The closer's chosen 0 / 30 / 50 / 100 % of write-offs' selling value |
| `tips_from_drawer` | `{card_tip_net, cash_tip_taken}` or null | Optional | Only under the venue's rule |
| `fictitious_cash` | number or null | Optional | Kč deducted for delivery or owner's tables |
| `fictitious_cash_unavailable` | boolean | Optional | A flagged table the till could not report |
| `excluded_cash` | number or null | Optional | Cash of products kept in their own drawer |
| `mirror_difference` | number or null | Optional | Signed; only when the venue turned it on |
| `cash_expected` | number or null | Degrades | **Null means unknowable** (no payment split), never 0 |
| `cash_expected_stored` | number or null | Degrades | As filed; a gap to `cash_expected` over 0,02 Kč is a finding |
| `cash_counted` | number or null | Degrades | |
| `difference` | number or null | Degrades | Counted − expected; negative = till short. Null when either side is null |
| `difference_items` | list of items | Required | Empty when the difference is 0 or null |
| `remainder` | `{amount, label_cs}` or null | Required | Non-null whenever the difference is non-zero and not fully itemised |
| `candidates` | list of `{code, amount, check_cs}` | Optional | Fit by size, no record; never subtracted |
| `terminal_check` | `{terminal_total, matched_combination_cs, gap}` or null | Degrades | Null when no slip was given |
| `voids` | `{count, value_gross, after_payment_count}` or null | Optional | Information only; never in the equation. Null = not measured |
| `closer_explanation` | `{cause, note_verbatim, at}` or null | Optional | Context, never an error |
| `manager_notes_verbatim` | list of strings | Optional | Approval note, correction reason; context, never flagged |
| `hospodskej_approval` | enum `approved` / `awaiting` / `unknown` | Optional | The closing's own state in the app |
| `manual_correction` | `{at, reason_verbatim, previous}` or null | Optional | |
| `findings` | list of `{level, text_cs, provenance}` | Required | `level`: `ok` / `check` / `bad` |
| `provenance` | list of strings | Required | Tool calls with arguments, or file and rows (rule 6) |

## Difference item

| Field | Type | Missing behaviour | Notes |
|---|---|---|---|
| `code` | enum, below | Required | |
| `label_cs` | string | Required | The Czech line shown to the manager; no person's name |
| `amount` | number | Required | Signed like the difference; Kč |
| `evidence_cs` | string | Required | The record that shows it |
| `provenance` | string | Required | Tool call or file row |
| `note` | boolean | Optional | `true` for a late rejection: `amount` 0, outside the sum |

Items + remainder = difference to the haléř.

## Enums

- **`state`**: `filed_balanced` (a closing exists and the difference is
  0 Kč), `filed_decomposed` (difference broken into items and remainder),
  `filed_not_computable` (expected cash unknowable), `missing` (no closing
  covers the day), `not_checked` (no source could be read).
- **`code`**: `rejected_operation`, `rejected_operations`,
  `mirror_difference`, `base_missing`, `qr_vouchers_double_deducted`,
  `terminal_vs_pos_card`, `card_tip_paid_from_drawer`, `fictitious_table_cash`,
  `fictitious_cash_counted_twice`, `own_drawer_products_cash`,
  `payment_method_not_entered`, `unrecorded_payout`, `unrecorded_deposit`,
  `write_off_deduction_not_in_count`, `void_after_payment_cash_kept`,
  `single_note_or_coins`, `foreign_currency_or_vouchers`,
  `rejected_after_closing` (note only). Candidates use the same codes.
- **`cause`** (closer's explanation, closed set): `tip_in_cash`,
  `card_terminal_mismatch`, `wrong_change`, `unrecorded_expense`, `unknown`.

## Worked example

```yaml
contract_version: 1
record_key: bistro-u-lipy_2026-12-18
venue_id: bistro-u-lipy
venue_name_verbatim: "Bistro U Lípy"
business_date: 2026-12-18
day_boundary: "den končí ve 04:00"
mode: full
run_timestamp: 2026-12-19T08:05:00+01:00
state: filed_decomposed
sources:
  - { source: hospodskej, kind: connector, as_of: 2026-12-18T23:58:00+01:00, coverage: "uzávěrka + pokladna" }
  - { source: terminal_slip, kind: file, as_of: 2026-12-18T23:55:00+01:00, coverage: "1 terminál" }
closings:
  - closing_id_verbatim: "7f3c2a10-5b1e-4c7d-9a61-2e8f0c4d9b11"
    closing_id_normalized: "7f3c2a10"
    window_start: 2026-12-17T23:49:00+01:00
    window_end: 2026-12-18T23:58:00+01:00
    currency: CZK
    revenue_gross: 52140.00
    payments:
      card: { amount: 34600.00, state: entered }
      qr: { amount: 1980.00, state: entered }
      meal_vouchers: { amount: null, state: not_configured }
      bank_transfer: { amount: null, state: not_configured }
      other: { amount: null, state: not_configured }
    cash_sales: 15560.00
    opening_base: 2000.00
    opening_base_source: previous_closing
    payouts: { advances: 500.00, purchases: 380.00, other: 0.00 }
    deposits: 0.00
    write_off_deduction: { amount: 0.00, percent: 0 }
    tips_from_drawer: null
    fictitious_cash: 640.00
    fictitious_cash_unavailable: false
    excluded_cash: null
    mirror_difference: null
    cash_expected: 16040.00
    cash_expected_stored: 16040.00
    cash_counted: 13800.00
    difference: -2240.00
    difference_items:
      - { code: rejected_operation, label_cs: "Zamítnutý výdej 200 Kč (18:40)", amount: -200.00,
          evidence_cs: "výdej se stavem zamítnuto, rozhodnuto před odevzdáním", provenance: "list_cash_operations 2026-12-17..2026-12-18" }
      - { code: base_missing, label_cs: "Základ 2 000 Kč nejspíš není v napočtené hotovosti", amount: -2000.00,
          evidence_cs: "s připočteným základem by rozdíl klesl na 40 Kč", provenance: "investigate_closing difference_items" }
    remainder: { amount: -40.00, label_cs: "Chybí v kase" }
    candidates:
      - { code: single_note_or_coins, amount: -40.00, check_cs: "rozpis po nominálech: chybí dvě dvacetikoruny?" }
    terminal_check: { terminal_total: 34910.00, matched_combination_cs: "kartě v pokladně se spropitným kartou 310 Kč", gap: 0.00 }
    voids: { count: 6, value_gross: 1486.00, after_payment_count: 3 }
    closer_explanation: { cause: unknown, note_verbatim: "Počítáno dvakrát, vyšlo to stejně.", at: 2026-12-18T23:57:00+01:00 }
    manager_notes_verbatim: []
    hospodskej_approval: awaiting
    manual_correction: null
    findings:
      - { level: ok, text_cs: "Terminál 34 910 Kč odpovídá kartě v pokladně se spropitným kartou a sedí.", provenance: "analyze_closing terminal_total=34910" }
      - { level: check, text_cs: "3 storna po zaplacení za 1 120 Kč; do hotovosti nevstupují.", provenance: "get_pos_voids_summary 2026-12-18" }
    provenance: ["investigate_closing 7f3c2a10", "get_closing 7f3c2a10", "list_cash_operations 2026-12-17..2026-12-18"]
uncovered_days: []
pattern_note_cs: null
corrections_handed_over:
  - { what_cs: "Ověřit, zda základ 2 000 Kč zůstal v šuplíku mimo napočtenou hotovost; pokud ano, opravit napočtenou hotovost s důvodem",
      where_in_app_cs: "Uzávěrky, detail uzávěrky, oprava", effect_cs: "rozdíl klesne na −240 Kč" }
  - { what_cs: "Potvrdit uzávěrku s poznámkou (nesedící kasa ji vyžaduje)", where_in_app_cs: "Uzávěrky, detail uzávěrky", effect_cs: "uzávěrka přestane čekat na potvrzení" }
approval_state: draft
approved_by: not given
approved_at: null
```

The same venue a day later, run at 01:10 before the closing was filed:

```yaml
contract_version: 1
record_key: bistro-u-lipy_2026-12-19
venue_id: bistro-u-lipy
venue_name_verbatim: "Bistro U Lípy"
business_date: 2026-12-19
day_boundary: "den končí ve 04:00"
mode: check
run_timestamp: 2026-12-20T01:10:00+01:00
state: missing
sources:
  - { source: hospodskej, kind: connector, as_of: 2026-12-20T00:52:00+01:00, coverage: "pokladna, žádná uzávěrka po 18. 12. 23:58" }
closings: []
uncovered_days:
  - { date: 2026-12-19, kind: open_tail, pos_revenue_gross: 41280.00 }
pattern_note_cs: null
corrections_handed_over: []
approval_state: draft
approved_by: not given
approved_at: null
```
