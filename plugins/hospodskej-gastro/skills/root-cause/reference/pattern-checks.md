# Pattern checks: clocks first, then computed

**Every check here is calculated in code and then read in plain words.** An
owner who has run a kitchen for fifteen years will test any claim that
"it's always Fridays" against what they remember, and a claim without
arithmetic behind it loses the room. Use `${CLAUDE_PLUGIN_ROOT}/shared/scripts/figures.py`
for counts and group-bys on a file, or a short script for trends; print the
figures block (`../../../shared/computed-figures.md`) and quote it.

## 0. The clock check, before any correlation

| Source | Usual clock | Typical trap |
|---|---|---|
| POS bills, Hospodskej data | Prague time, with zone | Business day after midnight belongs to the previous day |
| Data logger, wireless probe | Its own; often UTC, or never moved to winter or summer time | A one-hour shift since the last time change |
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
by supplier, delivery note, batch and item still run, because they do not
depend on the clock.

## 1. Clustering, always against a base rate

| Group by | Denominator (base rate) | Points at |
|---|---|---|
| Shift (ranní, odpolední, večerní) | Shifts worked (`list_shifts`), or covers per shift | Handover, staffing, a step that falls between shifts |
| Station | Dishes or drinks the station produced | Equipment, layout, a shared tool |
| Supplier | Deliveries or invoice lines from each (`list_invoices`) | The goods; the route into Chain 5 |
| Delivery or batch | Portions or kilos from each | One bad delivery or batch |
| Item or dish | Portions sold (POS) | The recipe, its prep, an ingredient |
| Weekday | Covers or sales per weekday | Volume, a weekly delivery, a cleaning day |
| Time of day | Sales per hour | Rush, a hot hold running long, end-of-service leftovers |

**State the share and the base rate together**: *"4 z 6 stížností jsou z
páteční večeře, která dělá 31 % týdenních kryt"*. A cluster without its
denominator is not a finding.

**Small numbers stay small.** Two of three is not a pattern; say so plainly
rather than dress it up. Where the denominator cannot be computed (no POS
item data, no shift plan), the check is reported as could not run, and raw
counts are shown as counts only.

**Clusters are described by shift, station or weekday, never by a person's
name.** If a pattern follows one person's shifts, the output says where it
concentrates and that the manager should look in person
(`../../../shared/approval-gates.md`), and the investigation continues to
what in the system allowed it.

## 2. Temperature trend before an excursion

From the venue's logger export or sheets (Hospodskej keeps no temperature
log). Read the shape, not only the limit:

| Shape | Usually means |
|---|---|
| Slow steady climb over hours | Failing compressor, iced evaporator, dirty condenser, a door not sealing |
| Step up at one moment | Door left open, power cut, a hot load put in, a setting changed |
| Sawtooth during service | Door openings; normal unless peaks stay high |
| Regular short peaks every few hours | Defrost cycle; normal for air temperature, check the schedule |
| Flat line, then nothing | Logger stopped or battery died: **missing data, never "in range"** |

Say whether the reading is **air or product**: a cold room's air can peak at
9 °C during a defrost while a pack's core barely moves. Compute the time
above the venue's limit (from its plan) between the last good and the first
bad reading, and print it as a window when the start is unknown.

## 3. Correlation with an event

A repair, an outage, a power cut, a new dish, a new supplier, a changed
recipe, a new member of the team on receiving. A change is a candidate cause,
including because a repair may have been done wrong. Sources: `outage-record`
files, service invoices (`list_invoices`, `get_invoice` for the service
firm), `list_recipes` / `get_recipe`, a supplier's first invoice date. **Gated
on the clock check.** Coincidence in time is one link of a chain, never the
whole chain.

## 4. Recurrence, read forward

Take the incident's `recurrence` and `related_records` as given and weight
them. `recurrence_prior_fix_failed` is the strongest input available: an
earlier fix either addressed a symptom or was never really done, and the
plan must say which. `no_searchable_history` is never written as a first
occurrence.

## Reporting

Three states, never collapsed: **found** (with figures), **checked, nothing
found** (*"stížnosti se neshlukují podle směny ani stanice"*: this is what
makes the supplier cluster meaningful), and **could not run** (with the
missing input). All three go in the appendix; the first two cite their
query, the third names what would let it run.
