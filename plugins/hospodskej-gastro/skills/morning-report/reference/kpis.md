# Morning KPIs

**Grain:** one venue, one business day (the venue's boundary, or the closing's
window). Hourly figures only for the peak line. Every KPI is computed in code
from the same run as its parts (`../../../shared/computed-figures.md`) and
carries its VAT basis.

## Definitions

| KPI | Formula | Source | Blank when |
|---|---|---|---|
| Tržba s DPH | Σ completed, non-voided bill totals in the window | `get_revenue` (the till's figure, VAT included), POS export | POS not synced for the whole window |
| Tržba bez DPH | Σ net line amounts; where the day has only gross, gross × the window's own net/gross ratio from item sales, labelled *"odhad"* | Hospodskej's stored net where the POS wrote it; POS export lines | No net and no usable ratio. Never a VAT rate from memory |
| Hosté (covers) | Guest count entered on the POS | `get_revenue`, POS export | The POS records no guest counts |
| Účtenky (bills) | Count of paid bills | `get_revenue`, POS export | POS partial |
| Průměrná útrata na hosta | Tržba bez DPH ÷ hosté | computed | Either part blank |
| Průměrný účet | Tržba (state which basis) ÷ účtenky | computed | Either part blank |
| Odpracované hodiny | Σ clocked hours in the window minus breaks; else planned shift hours, labelled *"plánované"* | attendance export; `list_shifts` | Neither exists |
| Tržba na hodinu práce | Tržba bez DPH ÷ odpracované hodiny | computed | Either part blank |
| Mzdové náklady | Hours × `GASTRO_LABOUR_RATE` (loaded average, never one person's wage) | rate per `../../../shared/secrets-and-rates.md` | Rate unset |
| Podíl práce (labour %) | Mzdové náklady ÷ tržba bez DPH × 100 | computed | Either part blank |
| Food cost % (teoretický) | Σ (portions sold × recipe cost per portion) ÷ tržba bez DPH of the same dishes × 100, plus coverage = share of food net revenue that has a recipe | recipes at prices actually paid (`estimate_recipe_cost`, `recipe-cost`), POS item sales | No dish has a recipe |
| Beverage cost % (teoretický) | Same, over drinks | same | No drink has a recipe or link |
| Storna | Count and gross value of voided items and bills; after-payment count apart | `get_pos_voids_summary` | Void data not read (an empty result can mean "none" or "not measured": say which is known) |
| Slevy | Count and gross value of discounts | `get_pos_voids_summary`, POS export | Not read |
| Odpisy v nákupních cenách | Σ cost of the day's write-offs: batch cost, else the movement's value, else average, else last purchase price; plus the count without any price | `analyze_write_offs` | No write-off data read. *"Žádné záznamy odpisů"* is a finding, not 0 Kč |
| Odchylka od předpovědi | (actual − forecast) ÷ forecast × 100, same VAT basis | `get_sales_forecast` | Forecast missing, or its basis unknown |
| Proti stejnému dni minulý týden | (actual − that day) ÷ that day × 100, same basis | stored `venue-day-record`, else that date in the source system | That day missing, closed or incomplete |

## Rules

**Never substitute a missing component.** Covers are not bills, planned hours
are not worked hours, gross is not net, a day with no data is not a zero day,
two of three tills are not the venue. A substitute that is used (planned
hours) is labelled on the figure itself.

**Ratios use net revenue.** Labour %, food and beverage cost % are costs
against revenue without VAT (Hospodskej's own rule). If net is an estimate,
every ratio built on it says *"odhad"*.

**Food cost here is theoretical.** It says what the dishes should have cost
by their recipes. The actual figure needs a stock count and belongs to
`stock-variance`; a daily report never presents theoretical as actual. The
coverage line is mandatory: *"food cost 31,2 % (z jídel s recepturou, 86 %
tržby kuchyně)"*.

**Targets compare, they do not judge.** With
`GASTRO_TARGET_FOOD_COST_PCT` or `GASTRO_TARGET_BEVERAGE_COST_PCT` set, show
the gap in points; without them, no "too high".

**Voids are information.** They were never revenue, so they are never
subtracted again and never priced as a loss. After-payment voids are the line
worth a manager's look. Voids and discounts are recorded by shift, never by
person.

**Write-offs say how they were read.** Hospodskej stores a free-text note and
an optional photo, not a reason list. Splitting write-offs into staff meals,
spoilage or breakage from the note is labelled *"podle poznámek"*. A write-off
with no note and no photo is a finding. Rejected kiosk write-offs are excluded;
pending ones count, because the stock is gone.

**Comparisons share a basis and a window.** Gross with gross, business day
with business day. A comparison across a different number of trading days is
marked approximate.

## Worked figures block

| Figure | Value | Computed from | Filter or query |
|---|---|---|---|
| Tržba s DPH | 52 140,00 Kč | get_revenue | business day 2026-12-18 |
| Tržba bez DPH | 45 318,60 Kč | stored net, exact | same |
| Hosté | 118 | POS guest counts | same |
| Průměrná útrata na hosta | 384,06 Kč bez DPH | 45 318,60 ÷ 118 | same run |
| Odpracované hodiny | 58,5 h | attendance export | 07:00–01:00 |
| Podíl práce | chybí | GASTRO_LABOUR_RATE unset | — |
