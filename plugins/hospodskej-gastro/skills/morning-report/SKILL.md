---
name: morning-report
description: "Writes the venue's morning report for the previous business day: safety lines first, then how fresh each source is, revenue against forecast and the same weekday last week, covers, average spend, labour %, voids, discounts and write-offs priced, the exceptions each with its consequence, and the decisions waiting today. Every figure is computed in code with its VAT basis and grain stated; a missing component leaves its figure blank instead of being replaced, and comparisons come only from stored day records, never from an earlier page. For today it drafts at most two traced moves (move a shift, add a prep batch, take a dish off, order now), each saying what was not checked; the manager decides and makes them. The reply keeps to about 150 words, the full page is saved, and inside the morning pulse it is safe to trigger unattended. Use when someone says \"ranní report\", \"jak jsme včera dopadli\", \"co mám dnes řešit\", \"morning report\" or \"how did we do last night\"."
compatibility: "Requires none. With the Hospodskej connector it reads get_day_overview, get_revenue, get_sales_forecast, get_pos_voids_summary, analyze_write_offs, list_shifts, who_is_on_shift, list_low_stock, list_expiring_stock, list_prep_tasks, list_hot_tickets and list_closings, plus the closing-record, outage-record, incident and stock-variance-record when those skills ran. Without it, it works from the POS day export, the shift plan and the write-off list the user gives. Labour % needs labour_rate or a confirmed setup rate and stays blank without one."
---

# Morning Report

The danger is not a missing number but one that is calm because a source did
not land. So freshness sits directly under safety, every gap is visible, and the
first three lines carry the day.

**Quick start**

```
→ The business day; safety lines, then freshness
→ Revenue vs forecast and same weekday; KPIs in code
→ Exceptions, losses, at most two moves, decisions; page + record saved
```

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup": business-day boundary, opening hours, stations, HACCP temperature
limits. Rates (`labour_rate`, `target_food_cost_pct`, `target_beverage_cost_pct`,
`outage_cost_per_hour`) resolve per `../../shared/secrets-and-rates.md`.

| Input | Source |
|---|---|
| Revenue, bills, covers, average spend | `get_revenue` for the day and the same weekday a week earlier; POS day export |
| Forecast; today's menu, reservations, weather, peak | `get_sales_forecast`; `get_day_overview` |
| Voids, discounts, write-offs | `get_pos_voids_summary`, `analyze_write_offs`; POS void report, write-off list |
| Shifts | `list_shifts` (yesterday and today), `who_is_on_shift` (now); shift plan |
| Stock risk, prep, urgent cards | `list_low_stock`, `list_expiring_stock`, `list_prep_tasks` for today, `list_hot_tickets` |
| Closing | `closing-record` from `daily-closing`, else `list_closings` |
| Outages, food-safety incidents, stock variance | `outage-record`, `incident`, `stock-variance-record` (`../../shared/contracts/`) |
| Stored day history | `venue-day-record` rows (dashboard store, else `report-output/records/`) |
| Temperatures | Logger export or HACCP sheet the user gives |

## Workflow

### Step 1 — Fix the business day

**The report is about the previous business day as the venue defines it**: the
boundary from setup or the closing's window. Run after the closing is filed
(`../../shared/scheduling.md`); if it is not, the report still runs and the
freshness line says *"uzávěrka zatím chybí"*.

### Step 2 — Safety lines first

**A safety line is an instruction, stated before any number.** It comes from
an open outage record with food at risk, an open incident (allergen exposure,
a guest's illness, a foreign body), a cold-room, fridge or freezer reading
above the venue's own limit, or an urgent card about food safety:
*"Chladicí box 2 měl v noci 9 °C (02:10–05:40, limit podle vašeho HACCP plánu
5 °C). Maso a mléčné výrobky z boxu 2 nevydávejte, dokud je někdo nezkontroluje."*

The limit is cited from the venue's plan; if it cannot be located, the line
says *"limit nenalezen"* and still leads. **No source is not "OK"**: say
*"teploty: bez zdroje, nekontrolováno"*, never *"teploty v pořádku"*.

### Step 3 — Freshness directly under safety

**Every source with its last timestamp, one line**
(`../../shared/absent-is-not-zero.md`), as in the example under Output.

### Step 4 — Output against forecast and the same weekday

**Comparisons come from stored records, never from an earlier page or from
memory.** `get_revenue` reports the till's figure with VAT; net only as
`reference/kpis.md` allows. The forecast is the one stored for that day. The
same weekday last week is its `venue-day-record` when one exists with
`data_complete: true`, else that date's figure from the source system, labelled.

### Step 5 — KPIs, computed in code

**Each KPI states its formula basis, VAT basis and grain, and a missing
component leaves it blank**, all per `reference/kpis.md`; an unset rate is named.
The figures block comes before the prose (`../../shared/computed-figures.md`).

### Step 6 — Exceptions, each with its consequence

**An exception is listed only with what it means for today or this week.**
Sources: the closing's remainder or a missing closing, voids after payment, a
stock-variance item, low or expiring stock that touches today's menu, undone
prep, a closing awaiting approval. No person is named as a cause.
*"Storna po zaplacení: 3 účty za 1 120 Kč, obvykle nejvýš 1. Důsledek: projít s
vedoucím směny; kdo stornoval, z pokladny poznat nelze."*

### Step 7 — Losses, priced honestly

**A loss is priced only from a stated basis, and an unpriced loss is
"neznámo", never 0 Kč.** Write-offs at cost are labelled *"odhad"* with the
count of unpriced items. An outage costs hours × `outage_cost_per_hour`; without
the rate, *"výpadek myčky 3 h 20 min, cena neznámo"*. A stock variance keeps its
sale price and cost figures apart.

### Step 8 — Today: at most two traced moves

**One or two moves for today, each traced, none applied**
(`reference/staffing-and-prep-move.md`).

### Step 9 — Decisions waiting

Closings awaiting approval (a mismatched one needs a manager note), pending
cash operations, kiosk write-offs awaiting review, and the moves from Step 8.
If nothing waits: *"Dnes nic k rozhodnutí."*

### Step 10 — Save the page and the day record

**The day record is written every run, complete or not, keyed
`<venue_id>_<YYYY-MM-DD>` so a re-run overwrites it.** A missing source makes
`data_complete: false` and its metrics `null`, never 0.

## Approval gates

The report applies nothing and sends nothing (`../../shared/approval-gates.md`).
A shift-change message to staff is drafted only on request and the manager sends
it. In an unattended run every proposal is `provisional`, *"čeká na
schválení"*.

## Output

The reply follows the length contract in `../../shared/replies.md` (about 150
words, hard limit 200):

*"Bistro U Lípy, pá 18. 12. Pokladna do 23:51, uzávěrka 23:58, teploty bez
zdroje.*
*Tržba 52 140 Kč s DPH, o 10,9 % nad předpovědí a 4,5 % nad minulým pátkem.*
*- Kasa: −40 Kč zbytek po rozkladu.*
*- Losos: zásoba na 14 porcí, předpověď na dnes 22.*
*K rozhodnutí: objednat losos do 10:00 (návrh na stránce).*
*Celá stránka: report-output/ranni-report-bistro-u-lipy-2026-12-18.html."*

The page `report-output/ranni-report-<venue_id>-<YYYY-MM-DD>.html` follows
`../../shared/artifact-style.md`. The record goes to
`report-output/records/<venue_id>_<YYYY-MM-DD>.json`. Run alone, it never
publishes the dashboard; it ends with the offered line from
`../../shared/command-center.md`.

## Edge cases and failure modes

- **Closed yesterday by opening hours.** *"Včera zavřeno podle otevírací
  doby"*, no KPIs, `data_complete: true`; never a 0 Kč day.
- **A holiday, event or closure on either day**: say so. For last week's, compare
  with the stored record two weeks back only if it exists.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | POS day export, shift plan and write-off list; everything else named as unchecked |
| Closing | *"uzávěrka chybí"* in freshness and among exceptions; never *"rozdíl 0 Kč"* |
| Forecast | *"předpověď chybí"*, no deviation; same-weekday comparison only |
| Recipes | Food and beverage cost % blank, with how many products lack one |

## Chain position

Member of Chain 3, `morning-venue-pulse`, and of Chain 4,
`breakdown-to-morning-report`. Hands over a `venue-day-record`.

## Reference files

- `reference/kpis.md`: Step 5, always, before any KPI is computed.
- `reference/staffing-and-prep-move.md`: Step 8, before drafting a move.
- `../../shared/contracts/venue-day-record.md`: Step 10.
