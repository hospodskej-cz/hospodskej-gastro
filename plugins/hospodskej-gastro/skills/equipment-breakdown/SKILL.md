---
name: equipment-breakdown
description: "Helps when a machine stops in a restaurant, café or bar. Opens every answer with the safety line (gas, electricity and water, CO2 in the cellar, steam), then ranks likely causes for the dishwasher, espresso machine, combi oven, fryer, fridges and cold room, ice machine, beer lines, POS and printers, or extraction, each with its evidence and the cheapest test. Reads the technician's words verbatim, error codes as displayed, the manual page, this unit's then the same model's service history, and photos; never diagnoses from an unclear photo or treats missing history as reliable. Says what food is at risk and hands it to incident-writeup, what to 86 tonight, drafts the service call and a maintenance suggestion, and emits an outage record whose ongoing duration stays empty, never 0. Use when someone says \"nejede myčka\", \"kávovar teče\", \"lednice nechladí\", \"konvektomat hází chybu\", \"pípa pění\", \"které stroje nás nejvíc zlobí\", \"the dishwasher is down\", \"the walk-in isn't cooling\"."
compatibility: "Requires none. Hospodskej models no equipment or maintenance records, so service history comes from the venue's own service book, technician reports, service invoices and photos. With the Hospodskej connector live it also reads search_wiki and get_wiki_article (service articles, manuals and technician contacts kept in the wiki), list_invoices and get_invoice (service-firm invoices, whose lines often say what was repaired), list_suppliers (the service firm's contact), list_recipes and get_revenue (service impact) and who_is_on_shift (who can act now, never who is at fault). Without it, it runs on the description, photos, the manual and the venue's own notes."
---

# Equipment breakdown

Friday, 19:40, full house, and the dishwasher stops with water on the floor.
Or the espresso machine drips from the group head, the combi oven shows a
code nobody recognises, the cold room reads 11 °C, the beer pours as foam,
the bon printer in the kitchen goes silent and tickets stop arriving.

What goes wrong without help is predictable. Someone resets the machine
three times and it comes back for ten minutes. Somebody opens a panel on a
live machine standing in water. Food sits in a dead fridge until close
because nobody worked out when it stopped cooling. The technician arrives
with the wrong part because the call said "nejde to". And next month the
same fault returns, because the service book says only "Opraveno."

**The largest part of the downtime is usually not the repair, it is working
out what is wrong**, with the evidence scattered across a service book, a
technician's last invoice, a manual in a drawer and a photo on someone's
phone. This skill pulls that together. **Safety leads, always**, before any
step that sends a person towards the machine.

**Quick start**

→ Safety line first, every time: the hazard instruction if any, then the standard line
→ Capture: which unit, when it stopped, symptom in their words, code as displayed, what was tried
→ Evidence: technician's words, manual page, this unit's history then the same model's, photos, readings
→ Rank causes: evidence, first check (cheapest, safe for staff or technician only), expected fix
→ Cold chain down → time above limit → hand off to incident-writeup
→ Tonight: what to 86, the workaround
→ Service call draft (DRŽENO without a contact); preventive-maintenance suggestion
→ Outage record for the morning report; ongoing = duration empty
→ "Které stroje nás nejvíc zlobí" → ranking by minutes and by frequency

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): the equipment list if kept, stations, opening hours, the business
day boundary, and service contacts.

| Input | Source | Form |
|---|---|---|
| The event | The person in chat, a staff message | Conversation, photo, video |
| Error code, display | Photo of the panel, read out | Image, text |
| Manual | The venue's copy, a manual in the wiki (`search_wiki`, `get_wiki_article`) | PDF, wiki |
| Service history | The service book, technician reports, service invoices (`list_invoices`, `get_invoice`), wiki service articles | Files, connector |
| Service contact | Setup, wiki service article, `list_suppliers` | Text |
| Temperatures | Probe readings, the unit's display, a logger export | Stated, photo, CSV |
| Menu and sales | `list_recipes`, `get_revenue`, the POS menu | Connector, file |
| Past outages | `report-output/records/outage/*.yaml` | `../../shared/contracts/outage-record.md` |

## Workflow

### Step 1 — Safety line, then capture the event

**Every output opens with the safety line, whatever the machine.** When a
hazard is present (gas smell, water near electrics, CO2 in a closed cellar,
steam or scalding water, hot oil or smoke), its instruction comes first;
the standard line follows, always:

*"Cítíte plyn: nemanipulujte s vypínači, nepoužívejte oheň, větrejte,
odejděte a zvenku volejte plynárenskou pohotovost 1239."*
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

**Each source is read for what it actually says.** The technician's words
verbatim; the error code matched to the manual's page, cited; the service
history of **this unit first, then the same model**; photos described, never
diagnosed when unclear; temperatures with where they were measured.
**"Opraveno." is useless as history**, and a coverage line says how many
entries say anything. **No history means unreported, not reliable.** Load
`reference/evidence-sources.md`.

### Step 3 — Rank the likely causes

Ordered by likelihood, every candidate under the same three headings:

- **Důkazy**: what supports it, with the source (service book entry, invoice
  line, manual page, photo).
- **První kontrola**: the cheapest, fastest check that separates it from the
  next candidate, marked *"zvládne obsluha bezpečně"* or *"jen technik"*.
- **Očekávaná oprava**: the likely fix and who does it.

*"Myčka nenapouští: 1. zavřený nebo ucpaný přívod vody (první kontrola:
ventil pod dřezem otevřený? sítko na hadici, obsluha, 2 minuty). 2. vadný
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

**What comes off the menu and what replaces the machine, in that order.**
Recipes do not record equipment, so the 86 list is proposed from the menu
and confirmed by the chef or bar lead, with POS names verbatim. Workarounds
that fit the venue's own rules: glasses washed by hand per the sanitační
řád, bottled beer instead of draught, cash only with a sign at the door,
paper tickets to the kitchen, bought ice. A card-terminal outage gets one
extra line: *"platby kartou nezapisujte do pokladny jako hotovost, jinak
nebude sedět uzávěrka."* Lost margin is estimated only with
`GASTRO_OUTAGE_COST_PER_HOUR` (`../../shared/secrets-and-rates.md`), as an
internal figure; without it, minutes only.

### Step 6 — Service call and preventive maintenance

**The service call is drafted for a person to send**, in an outbound block:
unit, make, model, serial if known, the symptom verbatim, error code, what
was tried, photos listed, when the venue is open for access, urgency. No
internal costs, no staff names. Without a service contact it is `DRŽENO`:
*"chybí kontakt na servis; je v servisním sešitu nebo ve wiki?"*

Then **one preventive-maintenance suggestion for this unit and this failure
mode**: descaling for a coffee machine on hard water, a condenser on the
cleaning plan for a cold room next to the fryer, line cleaning for the beer
system. The interval comes from the manual or the technician, never
invented. It becomes a reminder or checklist task the manager sets up in the
Hospodskej app, never a step that blocks a shift.

### Step 7 — Emit the outage record

Per `../../shared/contracts/outage-record.md`, saved as
`report-output/records/outage/<outage_ref>.yaml`. **An ongoing outage has `ended_at` and
`duration_minutes` empty, never 0**, because a zero ranks the machine still
down last. `technician_step` says whether someone has worked on it; an update
(restored, technician came) overwrites the same file. The record carries no
money: the morning report prices minutes with the rate.

### Step 8 — Batch mode: which machines hurt most

On *"které stroje nás nejvíc zlobí"*: read every outage record, the service
book and service invoices for the window, and print **two rankings, never
merged**: by total minutes and by number of stoppages. Ongoing outages are
excluded from the minutes ranking and listed above it; stoppages with
unknown duration count in frequency only, and the figure says how many.
State coverage: *"Eviduje jen poruchy zapsané přes tento plugin a v
servisním sešitu od <datum>."* Computed in code
(`../../shared/computed-figures.md`).

## Approval gates

Per `../../shared/approval-gates.md`: **everything is a draft.** The service
call is sent by a person. Nothing is written to Hospodskej (a wiki service
article update is handed over). The diagnosis stays advisory until the
person who worked on the machine confirms it, and the outage record says so
(`diagnosis_state`, `technician_step`). Asked to "close the ticket", it
writes the service-book note as a labelled draft: what was found, done, and
what to watch.

## Output

Per `../../shared/replies.md`: safety lines; freshness (*"Servisní sešit do
3. 9., faktury servisu do 30. 11."*); ranked causes under the three headings;
food at risk and the hand-off; tonight's 86 list and workaround; the service
call in `=== OBJEDNÁVKA SERVISU — K ODESLÁNÍ ===` … `=== KONEC ===`; the PM
suggestion; a figures block for every count, window and duration; the outage
record saved and summarised, never pasted.

## Edge cases and failure modes

- **Gas smell.** The answer is the safety instruction and nothing that sends
  anyone back inside; diagnosis waits for the gas service.
- **A breaker that trips again.** Not reset repeatedly; an electrician.
- **Fryer high-limit cut-out tripped.** Never bypassed; it is the last
  protection before an oil fire.
- **Under warranty.** Say that opening it may void the warranty; the call
  goes to the seller's service.
- **Photo is dark or blurred.** Describe what is visible, name what cannot be
  told apart, ask for another angle.
- **Technician and manual disagree.** Show both, with sources.
- **POS down mid-service.** Paper bills and a later entry are a closing risk:
  say how sales will reach the POS so the closing can be decomposed.
- **Brand-new machine, no history.** Manual and the same model elsewhere;
  say which.
- **Still down when the morning report runs.** Duration empty, leads the
  exceptions there.

## Degradation

| Not available | What happens |
|---|---|
| Service history | Runs on the manual, photos and the description; says *"žádná historie: neevidováno, ne spolehlivé"* |
| Manual | Error code reported verbatim, unexplained; candidates from history and symptoms, labelled |
| Hospodskej connector | No service invoices, wiki or sales; files and conversation carry it |
| Service contact | Service call `DRŽENO` |
| Outage cost rate | Minutes and hours only; names `GASTRO_OUTAGE_COST_PER_HOUR` once |
| Temperature readings | Food at risk reported as *"nelze určit"*, handed to `incident-writeup` anyway |

## Chain position

**Chain 4, breakdown-to-morning-report**, step 1: emits the outage record
that `morning-report` reads unchanged. The chain pauses while a person works
on the machine. Hands food at risk to `incident-writeup`.

## Reference files

| File | Load when |
|---|---|
| `reference/safety-first.md` | Step 1, always, before anything else |
| `reference/evidence-sources.md` | Steps 2 and 3 |
| `../../shared/contracts/outage-record.md` | Step 7 |
| `../../shared/computed-figures.md` | Steps 4 and 8, and any count |
| `../../shared/secrets-and-rates.md` | Step 5, when cost is asked |
