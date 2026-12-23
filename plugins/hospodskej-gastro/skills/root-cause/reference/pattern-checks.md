# Pattern checks: clocks first, then computed

**Every check here is calculated in code**
(`../../../shared/computed-figures.md`) **and then read in plain words.**

## 0. The clock check, before any correlation

| Source | Usual clock | Typical trap |
|---|---|---|
| POS bills, Hospodskej data | Prague time, with zone | Business day after midnight belongs to the previous day |
| Data logger, wireless probe | Its own; often UTC | A one-hour shift since the last time change |
| Temperature sheet | Written by hand | "8:00" written for a reading taken at 9:15 |
| Shift times, kiosk clock-ins | Prague time | Clock-in is when the button was pressed, not when work began |
| Delivery note | Handwritten or the driver's handheld | Printed at loading, not at arrival |

**Verify on one event seen in two sources**: the logger's door-open spike
against the delivery-note time, the last POS bill against the closing time,
a probe reading photographed with the logger's display beside it. Record the
offset found and the residual uncertainty.

Outcomes: `aligned` (offset known, stated), `offset_corrected` (e.g. logger
+60 min, corrected before use), `unverified`. **On `unverified`, every
time-dependent check is refused** and listed under "nešlo provést"; checks
by supplier, delivery note, batch and item still run.

## 1. Clustering, always against a base rate

| Group by | Denominator (base rate) |
|---|---|
| Shift | Shifts worked (`list_shifts`), or covers per shift |
| Station | Dishes or drinks the station produced |
| Supplier | Deliveries or invoice lines from each (`list_invoices`) |
| Delivery or batch | Portions or kilos from each |
| Item or dish | Portions sold (POS) |
| Weekday, time of day | Covers or sales per weekday, per hour |

A shift cluster points at handover or staffing, a station at equipment or a
shared tool, a supplier at the goods (Chain 5).

**State the share and the base rate together**: *"4 z 6 stížností jsou z
páteční večeře, která dělá 31 % týdenních kryt"*. A cluster without its
denominator is not a finding.

**Small numbers stay small** (*"3 stížnosti, z toho 2 v pátek: to není
vzorec"*). Where the denominator cannot be computed, the check is reported as
could not run, and raw counts are shown as counts only.

## 2. Temperature trend before an excursion

Read the shape, not only the limit:

| Shape | Usually means |
|---|---|
| Slow steady climb over hours | Failing compressor, dirty condenser, a door not sealing |
| Step up at one moment | Door left open, power cut, a hot load put in, a setting changed |
| Sawtooth during service | Door openings; normal unless peaks stay high |
| Regular short peaks every few hours | Defrost cycle; normal for air temperature, check the schedule before calling it an excursion |
| Flat line, then nothing | Logger stopped or battery died: **missing data, never "in range"** |

Say whether the reading is **air or product**. Compute the time
above the venue's limit (from its plan) between the last good and the first
bad reading, and print it as a window when the start is unknown.

## 3. Correlation with an event

A repair (it may have been done wrong), an outage, a power cut, a new dish or
supplier, a changed recipe. Sources: `outage-record` files, service invoices,
`list_recipes` / `get_recipe`, a supplier's first invoice date. **Gated on the
clock check.** Coincidence in time is one link of a chain, never the whole
chain.

## 4. Recurrence, read forward

Take the incident's `recurrence` and `related_records` as given and weight
them; `recurrence_prior_fix_failed` is the strongest input available.

## Reporting

Three states, never collapsed: **found** (with figures), **checked, nothing
found** (*"stížnosti se neshlukují podle směny ani stanice"*), and **could not
run** (with the missing input). All three go in the appendix; the first two
cite their query, the third names what would let it run.
