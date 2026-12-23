# Morning KPIs

**Grain:** one venue, one business day (the venue's boundary, or the closing's
window). Hourly figures only for the peak line. Every KPI carries its VAT basis,
and a computed one is blank when either part is blank.

## Definitions

| KPI | Formula | Source | Blank when |
|---|---|---|---|
| Tržba s DPH | Σ completed, non-voided bill totals in the window | `get_revenue` (VAT included), POS export | POS not synced for the whole window |
| Tržba bez DPH | Σ net line amounts; where the day has only gross, gross × the window's own net/gross ratio from item sales, labelled *"odhad"* | Hospodskej's stored net; POS export lines | No net and no usable ratio. Never a VAT rate from memory |
| Hosté (covers) | Guest count entered on the POS | `get_revenue`, POS export | No guest counts on the POS |
| Účtenky (bills) | Count of paid bills | same | POS partial |
| Průměrná útrata na hosta | Tržba bez DPH ÷ hosté | computed | |
| Průměrný účet | Tržba (state which basis) ÷ účtenky | computed | |
| Odpracované hodiny | Σ clocked hours in the window minus breaks; else planned shift hours, labelled *"plánované"* | attendance export; `list_shifts` | Neither exists |
| Tržba na hodinu práce | Tržba bez DPH ÷ odpracované hodiny | computed | |
| Mzdové náklady | Hours × `labour_rate` (loaded average, never one person's wage) | rates page | Rate unset |
| Podíl práce (labour %) | Mzdové náklady ÷ tržba bez DPH × 100 | computed | |
| Food cost % (teoretický) | Σ (portions sold × recipe cost per portion) ÷ tržba bez DPH of the same dishes × 100, plus coverage = share of food net revenue that has a recipe | `estimate_recipe_cost` or `recipe-cost` (prices actually paid), POS item sales | No dish has a recipe |
| Beverage cost % (teoretický) | Same, over drinks | same | No drink has a recipe or link |
| Storna | Count and gross value of voided items and bills; after-payment count apart | `get_pos_voids_summary` | Not read, or empty with nothing to show it was measured |
| Slevy | Count and gross value of discounts | `get_pos_voids_summary`, POS export | Not read |
| Odpisy v nákupních cenách | Σ cost of the day's write-offs: batch cost, else the movement's value, else average, else last purchase price; plus the count without any price | `analyze_write_offs` | Not read. *"Žádné záznamy odpisů"* is a finding, not 0 Kč |
| Odchylka od předpovědi | (actual − forecast) ÷ forecast × 100, same VAT basis | `get_sales_forecast` | Forecast missing, or its basis unknown |
| Proti stejnému dni minulý týden | (actual − that day) ÷ that day × 100, same basis | stored `venue-day-record`, else that date in the source system | That day missing, closed or incomplete |

## Rules

**Never substitute a missing component.** Covers are not bills, planned hours
are not worked hours, gross is not net, two of three tills are not the venue.

**Ratios use net revenue** (Hospodskej's own rule). If net is an estimate, every
ratio built on it says *"odhad"*.

**Food cost here is theoretical**, never presented as actual: the actual needs a
stock count and belongs to `stock-variance`. The coverage line is mandatory:
*"food cost 31,2 % (z jídel s recepturou, 86 % tržby kuchyně)"*.

**Targets compare.** With `target_food_cost_pct` or `target_beverage_cost_pct`
set, show the gap in points; without them, no "too high".

**Voids are information**: never subtracted from revenue again and never priced
as a loss. Voids and discounts are recorded by shift, never by person.

**Write-offs say how they were read.** Splitting them into staff meals, spoilage
or breakage from the free-text note is labelled *"podle poznámek"*. A write-off
with no note and no photo is a finding. Rejected kiosk write-offs are excluded;
pending ones count.

**Comparisons share a basis and a window.** A comparison across a different
number of trading days is marked approximate.
