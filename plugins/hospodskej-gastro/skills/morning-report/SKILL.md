---
name: morning-report
description: "Writes the venue's morning report for the previous business day: safety lines first, then how fresh each source is, revenue against forecast and the same weekday last week, covers, average spend, labour %, voids, discounts and write-offs priced, the exceptions each with its consequence, and the decisions waiting today. Every figure is computed in code with its VAT basis and grain stated; a missing component leaves its figure blank instead of being replaced, and comparisons come only from stored day records, never from an earlier page. For today it drafts at most two traced moves (move a shift, add a prep batch, take a dish off, order now), each saying what was not checked; the manager decides and makes them. The reply keeps to about 150 words, the full page is saved, and inside the morning pulse it is safe to trigger unattended. Use when someone says \"ranní report\", \"jak jsme včera dopadli\", \"co mám dnes řešit\", \"morning report\" or \"how did we do last night\"."
compatibility: "Requires none. With the Hospodskej connector it reads get_day_overview, get_revenue, get_sales_forecast, get_pos_voids_summary, analyze_write_offs, list_shifts, who_is_on_shift, list_low_stock, list_expiring_stock, list_prep_tasks, list_hot_tickets and list_closings, plus the closing-record, outage-record, incident and stock-variance-record when those skills ran. Without it, it works from the POS day export, the shift plan and the write-off list the user gives. Labour % needs GASTRO_LABOUR_RATE or a confirmed setup rate and stays blank without one."
---

# Morning Report

Every manager starts the day by piecing yesterday together from the POS app,
the closing, the staff chat and a look into the cold room. The danger is not a
missing number; it is a calm number that is calm because a source did not
land. A POS that stopped syncing at 21:00 looks like a quiet Friday, a week of
no recorded write-offs looks like a perfect kitchen, a missing closing looks
like a balanced one.

So this report puts freshness directly under safety, makes every gap visible,
and stays short: the manager reads it between deliveries, and the first three
lines must carry the day. The detail lives on the page.

**Quick start**

```
→ Venue setup; the business day by the venue's boundary, not midnight
→ Safety lines first: cold-room alarm, open food-safety incident, outage hitting food
→ Freshness directly under safety: every source with its last timestamp
→ Revenue vs forecast and vs the same weekday last week, from stored records only
→ KPIs computed in code (reference/kpis.md); a missing part leaves the KPI blank
→ Exceptions, each with its consequence for today
→ Losses priced: write-offs at cost as "odhad", an outage without a rate "neznámo"
→ At most two traced moves for today, drafted, never applied
→ Decisions waiting, or "Dnes nic k rozhodnutí."
→ Page + venue-day-record saved; reply about 150 words, hard 200
```

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup": business-day boundary, opening hours, stations, HACCP temperature
limits, and whether rates are set (`../../shared/secrets-and-rates.md`).

| Input | Source | Form |
|---|---|---|
| Revenue, bills, covers, average spend | `get_revenue` for the day and the same weekday a week earlier | Connector; POS day export |
| Forecast | `get_sales_forecast` for the day | Connector |
| Today: menu, reservations, weather, expected peak | `get_day_overview` | Connector |
| Voids and discounts | `get_pos_voids_summary` | Connector; POS void report |
| Write-offs | `analyze_write_offs` | Connector; write-off list |
| Shifts | `list_shifts` (yesterday and today), `who_is_on_shift` (now) | Connector; shift plan |
| Stock risk | `list_low_stock`, `list_expiring_stock` | Connector |
| Prep | `list_prep_tasks` for today | Connector |
| Urgent open cards | `list_hot_tickets` | Connector |
| Closing | `closing-record` from `daily-closing`, else `list_closings` | `../../shared/contracts/closing-record.md` |
| Outages | `outage-record` from `equipment-breakdown` | `../../shared/contracts/outage-record.md` |
| Food-safety incidents | `incident` from `incident-writeup` | `../../shared/contracts/incident.md` |
| Stock variance | `stock-variance-record` | `../../shared/contracts/stock-variance-record.md` |
| Stored day history | `venue-day-record` rows (dashboard store, else `report-output/records/`) | `../../shared/contracts/venue-day-record.md` |
| Temperatures | Logger export or HACCP sheet the user gives | File |
| Rates | `GASTRO_LABOUR_RATE`, `GASTRO_TARGET_FOOD_COST_PCT`, `GASTRO_TARGET_BEVERAGE_COST_PCT`, `GASTRO_OUTAGE_COST_PER_HOUR` | Environment, else setup |

## Workflow

### Step 1 — Fix the business day

**The report is about the previous business day as the venue defines it.** A
bar that closes at 02:00 books 01:30 sales to the day before. Use the boundary
from setup or the closing's window; if neither is known, say which sales sit
in the ambiguous hours. Run after the closing is filed
(`../../shared/scheduling.md`); if it is not, the report still runs and the
freshness line says *"uzávěrka zatím chybí"*.

### Step 2 — Safety lines first

**A safety line is an instruction, stated before any number.** It comes from
an open outage record with food at risk, an open incident (allergen exposure,
a guest's illness, a foreign body), a cold-room, fridge or freezer reading
above the venue's own limit in a logger export or HACCP sheet, or an urgent
card about food safety:
*"Chladicí box 2 měl v noci 9 °C (02:10–05:40, limit podle vašeho HACCP plánu
5 °C). Maso a mléčné výrobky z boxu 2 nevydávejte, dokud je někdo nezkontroluje."*

The limit is cited from the venue's plan; if it cannot be located, the line
says *"limit nenalezen"* and still leads. **No source is not "OK"**: without a
temperature source the freshness line says *"teploty: bez zdroje,
nekontrolováno"*, never *"teploty v pořádku"*.

### Step 3 — Freshness directly under safety

**Every source with its last timestamp, one line**
(`../../shared/absent-is-not-zero.md`). Yesterday's file is never reused
silently; a partial source is reported as partial.
*"Pokladna do 01:58 (2 ze 2 pokladen), uzávěrka odevzdána 02:12, odpisy do
23:40, směny z plánu, teploty bez zdroje."*

### Step 4 — Output against forecast and the same weekday

**Comparisons come from stored records, never from an earlier page or from
memory.** Actual revenue from `get_revenue`, which reports the till's figure
with VAT; net only as `reference/kpis.md` allows. The forecast is the one
stored for that day. The same weekday last week is its `venue-day-record` when
one exists with `data_complete: true`, else that date's figure from the
source system. A day without data there is missing, not zero; a holiday,
event or closure on either side is named.
*"Pá 18. 12.: tržba 52 140 Kč s DPH, předpověď 47 000 Kč (+10,9 %), minulý pátek
49 880 Kč (+4,5 %)."*

### Step 5 — KPIs, computed in code

**Each KPI states its formula basis, VAT basis and grain, and a missing
component leaves it blank** (`reference/kpis.md`). Covers are never silently
replaced by bills, planned hours are labelled as planned, food cost runs only
over products with a recipe and says the coverage. Labour % without a rate is
blank with the rate that would fill it. The figures block is written before
the prose (`../../shared/computed-figures.md`).

### Step 6 — Exceptions, each with its consequence

**An exception is listed only with what it means for today or this week.**
Sources: the closing's remainder or a missing closing (from the
closing-record), voids after payment, a stock-variance item, low or expiring
stock that touches today's menu, undone prep, a closing awaiting approval.
*"Storna po zaplacení: 3 účty za 1 120 Kč, obvykle nejvýš 1. Důsledek: projít s
vedoucím směny; kdo stornoval, z pokladny poznat nelze."*
No person is named as a cause (`../../shared/approval-gates.md`). Three
exceptions in the reply, the rest on the page.

### Step 7 — Losses, priced honestly

**A loss is priced only from a stated basis, and an unpriced loss is
"neznámo", never 0 Kč.** Write-offs at cost are labelled *"odhad"* (the cost
mixes batch, average and last purchase prices) with the count of unpriced
items. An outage costs hours × `GASTRO_OUTAGE_COST_PER_HOUR`; without the rate,
*"výpadek myčky 3 h 20 min, cena neznámo"*. A stock variance keeps its sale
price and cost figures apart. Voids are not a loss: a voided item was never
revenue.

### Step 8 — Today: at most two traced moves

**One or two moves for today, each traced, none applied**
(`reference/staffing-and-prep-move.md`): move one shift, add a prep batch,
take a dish off, order now. Each names its trigger in numbers, its consequence
and what was not checked. Nothing is re-planned wholesale.

### Step 9 — Decisions waiting

Closings awaiting approval (a mismatched one needs a manager note), pending
cash operations, kiosk write-offs awaiting review, and the moves from Step 8.
If nothing waits: *"Dnes nic k rozhodnutí."*

### Step 10 — Save the page and the day record

**The day record is written every run, complete or not, keyed
`<venue_id>_<YYYY-MM-DD>` so a re-run overwrites it.** A missing source makes
`data_complete: false` and its metrics `null`, never 0.

## Approval gates

The report applies nothing and sends nothing. A move is a draft; the manager
makes it in the Hospodskej app or the POS. A shift-change message to staff is
drafted only on request and the manager sends it. In an unattended run every
proposal is `provisional` and listed as *"čeká na schválení"*
(`../../shared/approval-gates.md`).

## Output

The reply follows the length contract in `../../shared/replies.md`: about 150
words, hard limit 200, counted before sending; safety lines first and outside
the count; then venue, day and freshness in one line, the headline, up to three
exceptions, decisions waiting, where the page is:

*"Bistro U Lípy, pá 18. 12. Pokladna do 23:51, uzávěrka 23:58, teploty bez
zdroje.*
*Tržba 52 140 Kč s DPH, o 10,9 % nad předpovědí a 4,5 % nad minulým pátkem.*
*- Kasa: −40 Kč zbytek po rozkladu (základ a zamítnutý výdej vysvětleny).*
*- Odpisy 1 860 Kč v nákupních cenách (odhad), 2 položky bez ceny.*
*- Losos: zásoba na 14 porcí, předpověď na dnes 22.*
*K rozhodnutí: objednat losos do 10:00 (návrh na stránce).*
*Celá stránka: report-output/ranni-report-bistro-u-lipy-2026-12-18.html."*

The page `report-output/ranni-report-<venue_id>-<YYYY-MM-DD>.html` follows
`../../shared/artifact-style.md` (safety strip, freshness banner, stat tiles
with their comparison named, figures block). The record goes to
`report-output/records/<venue_id>_<YYYY-MM-DD>.json`. Run alone, it never
publishes the dashboard; only `morning-venue-pulse` does. It ends with the
offered line from `../../shared/command-center.md`.

## Edge cases and failure modes

- **Closed yesterday by opening hours.** *"Včera zavřeno podle otevírací
  doby"*, no KPIs, `data_complete: true`; never a 0 Kč day.
- **One of two tills did not sync.** Revenue says *"1 ze 2 pokladen"*, names
  the missing one, and the KPIs built on it stay blank. Never scaled up.
- **No covers entered on the POS.** Average spend per cover is blank; average
  per bill is shown and labelled as such.
- **Same weekday last week was a holiday** (or an event, or closed): say so
  and compare with the stored record two weeks back only if it exists.
- **Forecast missing.** The forecast line says *"předpověď chybí"*; no
  deviation is computed.
- **Rate unset.** Labour % and outage cost are blank with the variable that
  would fill them; a placeholder rate, if used, is labelled and stays internal.
- **Two venues.** One report per venue; the connector reads one venue.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | POS day export, shift plan and write-off list; everything else named as unchecked |
| Closing | *"uzávěrka chybí"* in freshness and among exceptions; never *"rozdíl 0 Kč"* |
| Forecast | No forecast deviation; same-weekday comparison only |
| Stored day record for last week | That date's figure from the source system, labelled; no older page used |
| Attendance | Labour hours from the plan, labelled *"plánované hodiny"* |
| Recipes | Food and beverage cost % blank, with how many products lack one |
| Temperature source | *"teploty: bez zdroje, nekontrolováno"* |
| Code execution | *"Spočítáno čtením, ne výpočtem — ověřte."*, figures block kept |

## Chain position

Member of Chain 3, `morning-venue-pulse` (after `daily-closing` in check mode,
before the publish), and of Chain 4, `breakdown-to-morning-report`. It reads
`closing-record`, `outage-record`, `incident` and `stock-variance-record`, and
hands over a `venue-day-record`.

## Reference files

| File | Load when |
|---|---|
| `reference/kpis.md` | Step 5, always, before any KPI is computed |
| `reference/staffing-and-prep-move.md` | Step 8, before drafting a move |
| `../../shared/absent-is-not-zero.md` | Steps 2 to 4 |
| `../../shared/computed-figures.md` | Before any figure |
| `../../shared/replies.md` | Output: the length contract |
| `../../shared/contracts/venue-day-record.md` | Step 10 |
