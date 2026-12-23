---
name: equipment-breakdown
description: "Helps when a machine stops in a restaurant, café or bar. Opens every answer with the safety line (gas, electricity and water, CO2 in the cellar, steam), then ranks likely causes for the dishwasher, espresso machine, combi oven, fryer, fridges and cold room, ice machine, beer lines, POS and printers, or extraction, each with its evidence and the cheapest test. Reads the technician's words verbatim, error codes as displayed, the manual page, this unit's then the same model's service history, and photos; never diagnoses from an unclear photo or treats missing history as reliable. Says what food is at risk and hands it to incident-writeup, what to 86 tonight, drafts the service call and a maintenance suggestion, and emits an outage record whose ongoing duration stays empty, never 0. Use when someone says \"nejede myčka\", \"kávovar teče\", \"lednice nechladí\", \"konvektomat hází chybu\", \"pípa pění\", \"které stroje nás nejvíc zlobí\", \"the dishwasher is down\", \"the walk-in isn't cooling\"."
compatibility: "Requires none. Hospodskej models no equipment or maintenance records, so service history comes from the venue's own service book, technician reports, service invoices and photos. With the Hospodskej connector live it also reads search_wiki and get_wiki_article (service articles, manuals and technician contacts kept in the wiki), list_invoices and get_invoice (service-firm invoices, whose lines often say what was repaired), list_suppliers (the service firm's contact), list_recipes and get_revenue (service impact) and who_is_on_shift (who can act now, never who is at fault). Without it, it runs on the description, photos, the manual and the venue's own notes."
---

# Equipment breakdown

**Safety leads, always**, before any step that sends a person towards the
machine.

**Quick start**

→ Safety line first, every time; then capture, evidence, ranked causes
→ Cold chain down → time above limit → hand off to incident-writeup
→ Tonight's 86 list and workaround; service call and maintenance drafts
→ Outage record; ongoing = duration empty
→ "Které stroje nás nejvíc zlobí" → ranking by minutes and by frequency

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): the equipment list if kept, stations, opening hours, the business
day boundary, and service contacts.

| Input | Source |
|---|---|
| The event, the error code | Chat, a staff message, photo or video of the panel |
| Manual | The venue's copy, the wiki (`search_wiki`, `get_wiki_article`) |
| Service history | The service book, technician reports, service invoices (`list_invoices`, `get_invoice`), wiki service articles |
| Service contact | Setup, wiki service article, `list_suppliers` |
| Temperatures | Probe readings, the unit's display, a logger export |
| Menu and sales | `list_recipes`, `get_revenue`, the POS menu |
| Past outages | `report-output/records/outage/*.yaml` |

## Workflow

### Step 1 — Safety line, then capture the event

**Every output opens with the safety line, whatever the machine.** When a
hazard is present (gas smell, water near electrics, CO2 in a closed cellar,
steam or scalding water, hot oil or smoke), its instruction from
`reference/safety-first.md` comes first. For gas:
*"Nemanipulujte s vypínači ani spotřebiči, nepoužívejte oheň, otevřete okna a
dveře, odveďte lidi ven a zvenku volejte plynárenskou pohotovost 1239."*

The standard line follows, always, hazard or not:
*"Postupujte podle bezpečnostních pokynů podniku. Toto není bezpečnostní
posouzení."*

A false alarm never removes the standard line, and an uncertain hazard is a
hazard: `safety_flagged` is set with its reason. Load
`reference/safety-first.md`.

Then capture: the unit (as the venue calls it, make and model from the plate
if visible), the station, when it stopped (time with zone, the words kept),
the symptom **in the person's words**, the error code **exactly as
displayed**, and what was already tried. "Restartovali jsme a zase to šlo"
repeated is a finding, not a fix.

### Step 2 — Read the evidence

**This unit's history first, then the same model's. No history means
unreported, not reliable.** Load `reference/evidence-sources.md`.

### Step 3 — Rank the likely causes

Ordered by likelihood, every candidate under the same three headings:

- **Důkazy**: what supports it, with the source (service book entry, invoice
  line, manual page, photo).
- **První kontrola**: the cheapest, fastest check that separates it from the
  next candidate, marked *"zvládne obsluha bezpečně"* or *"jen technik"*.
- **Očekávaná oprava**: the likely fix and who does it.

*"Myčka nenapouští: 1. zavřený nebo ucpaný přívod vody (první kontrola:
ventil pod dřezem, sítko na hadici; obsluha, 2 minuty). 2. vadný
napouštěcí ventil (měněn 3. 9., servisní sešit; jen technik)."*

**A candidate with no citation is labelled *"odhad"***, not omitted. A tie is
stated with the check that breaks it. The first check never asks staff to
open panels, bypass a safety device or work on a live machine.

### Step 4 — Food at risk

**When cold or hot holding is down, food leads the diagnosis.** Take the
**last reading known to be in range**, not the moment someone noticed, and
compute in code the window above the venue's limit (from its HACCP plan,
never from memory). An unknown start is a window, not a guess: *"Poslední
dobrý záznam 22:00, teď 07:30 a 11 °C: zboží mohlo být nad limitem až 9,5
hodiny."* The skill never declares food safe or unsafe; it moves what can be
moved, says *"nic z boxu nevydávat, dokud nerozhodnete"*, and hands the unit's
contents and the window to `incident-writeup`.

### Step 5 — Tonight's service

**What comes off the menu and what replaces the machine, in that order.** The
86 list is proposed from the menu and confirmed by the chef or bar lead, with
POS names verbatim. Workarounds fit the venue's own rules (glasses washed by
hand per the sanitační řád, bottled beer instead of draught, paper tickets to
the kitchen). A card-terminal outage gets one extra line: *"platby kartou
nezapisujte do pokladny jako hotovost, jinak nebude sedět uzávěrka."* Lost
margin is estimated only with `outage_cost_per_hour`
(`../../shared/secrets-and-rates.md`), as an internal figure; without it,
minutes only.

### Step 6 — Service call and preventive maintenance

**The service call is drafted for a person to send**, in an outbound block:
unit, make, model, serial if known, the symptom verbatim, error code, what
was tried, photos listed, when the venue is open for access, urgency. No
internal costs, no staff names. Without a service contact it is `DRŽENO`:
*"chybí kontakt na servis; je v servisním sešitu nebo ve wiki?"*

Then **one preventive-maintenance suggestion for this unit and this failure
mode** (descaling for a coffee machine on hard water, a condenser on the
cleaning plan). The interval comes from the manual or the technician, never
invented. The manager sets it up as a reminder or checklist task, never a step
that blocks a shift.

### Step 7 — Emit the outage record

Per `../../shared/contracts/outage-record.md`, saved as
`report-output/records/outage/<outage_ref>.yaml`. **An ongoing outage has
`ended_at` and `duration_minutes` empty, never 0**, because a zero ranks the
machine still down last. An update overwrites the same file.

### Step 8 — Batch mode: which machines hurt most

On *"které stroje nás nejvíc zlobí"*: read every outage record, the service
book and service invoices for the window, and print **two rankings, never
merged**: by total minutes and by number of stoppages. Ongoing outages are
excluded from the minutes ranking and listed above it; stoppages with
unknown duration count in frequency only, and the figure says how many.
State coverage: *"Eviduje jen poruchy zapsané přes tento plugin a v
servisním sešitu od <datum>."*

## Approval gates

Per `../../shared/approval-gates.md`: **everything is a draft**, including a
wiki service article update. The diagnosis stays advisory until the person who
worked on the machine confirms it, and the outage record says so
(`diagnosis_state`, `technician_step`). Asked to "close the ticket", it writes
the service-book note as a labelled draft: what was found, done, and what to
watch.

## Output

Per `../../shared/replies.md`: safety lines; freshness (*"Servisní sešit do
3. 9., faktury servisu do 30. 11."*); ranked causes; food at risk and the
   hand-off; tonight's 86 list and workaround; the service call in
   `=== OBJEDNÁVKA SERVISU — K ODESLÁNÍ ===`; the maintenance suggestion; a
   figures block for every count, window and duration
   (`../../shared/computed-figures.md`); the outage record, summarised.

## Edge cases and failure modes

- **Gas smell.** The answer is the safety instruction and nothing that sends
  anyone back inside; diagnosis waits for the gas service.
- **Under warranty.** Say that opening it may void the warranty; the call
  goes to the seller's service.
- **Technician and manual disagree.** Show both, with sources.
- **POS down mid-service.** Paper bills and a later entry are a closing risk:
  say how sales will reach the POS so the closing can be decomposed.

## Degradation

| Not available | What happens |
|---|---|
| Service history | Runs on the manual, photos and the description; says *"žádná historie: neevidováno, ne spolehlivé"* |
| Temperature readings | Food at risk reported as *"nelze určit"*, handed to `incident-writeup` anyway |

## Chain position

Step 1 of **Chain 4, breakdown-to-morning-report**: emits the outage record
for `morning-report`. Hands food at risk to `incident-writeup`.

## Reference files

| File | Load when |
|---|---|
| `reference/safety-first.md` | Step 1, always, before anything else |
| `reference/evidence-sources.md` | Steps 2 and 3 |
