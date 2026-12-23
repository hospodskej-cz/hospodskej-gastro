# Hospodskej Gastro

The gastro plugin. Skills for the work a restaurant, café or bar actually runs
on: reconciling the daily closing down to concrete items, the morning numbers,
stock variance against what the POS sold, supplier invoices into stock,
ordering, food-safety incidents and corrective actions, equipment breakdowns,
event and catering offers, and recipe and menu costing.

Built by Hospodskej from what running real Czech venues taught the product,
modelled on the structure of Anthropic's *Claude for Manufacturing*: shared
rules, typed hand-off contracts, small atomic skills, and chains that join
them with named approval gates.

**You do not need to memorise anything.** Say what you need in your own words
("udělej uzávěrku", "proč nesedí sklad", "ranní report") and the right skill
picks it up. **Every skill that would change or send something stops first**
and shows you exactly what it would do.

## Getting started

1. Install the plugin from the Claude plugin directory, or in Claude Code:
   `claude plugin marketplace add hospodskej-cz/hospodskej-gastro`, then
   `claude plugin install hospodskej-gastro@hospodskej`.
2. Connect the **Hospodskej** connector in your Claude connector settings if
   your venue uses Hospodskej. It is read-only and scoped to one venue.
3. Say **"nastav nám podnik"** / "set us up". Onboarding asks what you use,
   one question at a time, and never blocks on an unknown.

**No connector?** Every skill except the live dashboard publish still works
from files: POS exports, invoice PDFs and photos, stock count sheets,
accounting exports. A file you drag in is a valid first source.

## What you can say

### Core
- **onboarding**: "nastav nám podnik", "set us up", "změnila se otevírací
  doba", "přidali jsme druhou provozovnu". Sets up one venue: systems, business
  day boundary, opening hours, stations, suppliers, templates, rates; ends with
  the list of what is missing and which skills it limits.
- **data-consolidate**: "dej data dohromady", "proč nesedí pokladna se
  skladem". Joins POS sales, payments, closings, stock, invoices, recipes and
  shifts into one dataset for one business-day window, and explains every key
  that does not match.
- **custom-connector**: "napoj naši pokladnu", "máme Pohodu", "umíš se
  dostat do Dotykačky?". Works down a seven-rung ladder from an existing MCP to a
  scheduled export, and stops at the highest rung that works.

### Money
- **daily-closing**: "udělej uzávěrku", "proč nesedí kasa", "rozepiš
  rozdíl". Reconciles cash, card, vouchers, tips and cash operations against
  the POS and breaks every difference into concrete items. Never leaves a
  difference "unexplained".
- **morning-report**: "ranní report", "jak jsme včera dopadli", "co mám
  dnes řešit". Revenue against forecast and the same weekday, covers, average
  bill, labour %, voids, write-offs priced, and the few things to decide today.
- **stock-variance**: "proč nesedí sklad", "vyhodnoť inventuru", "kam mizí
  pivo". Compares counted stock with what the POS sold through recipes, and
  decomposes the variance into concrete causes.

### Purchasing
- **invoice-intake**: "zpracuj fakturu", "naskladni dodák", "proč je
  faktura dražší". Reads supplier invoices into stock lines, flags unit and
  price changes, duplicates, credit notes and deposits.
- **reorder**: "co mám objednat", "připrav objednávky". Order drafts per
  supplier from stock levels, pars, forecast and delivery days.
- **supplier-sourcing**: "najdi jiného dodavatele", "porovnej nabídky".
  Price requests in a comparable format, a code-computed comparison, and a
  recommendation; the buyer decides.

### Kitchen & quality
- **incident-writeup**: "zapiš incident", "host si stěžuje", "lednice
  měla 9 °C". Food-safety and quality incidents: what happened, which rule it
  breaks, which portions and batches are affected and where they are, what was
  done, and whether it happened before.
- **root-cause**: "proč se to stalo", "nápravné opatření". One timeline,
  pattern checks in code, ranked candidate causes with evidence for and
  against, and a corrective-action plan.

### Operations
- **equipment-breakdown**: "nejede myčka", "kávovar teče", "lednice
  nechladí". Safety first, then ranked causes with the cheapest test, food at
  risk, and an outage record for the morning report.

### Events & menu
- **event-inquiry-intake**: "přišla poptávka na akci", "firemní večírek pro
  60 lidí". Reads the inquiry, lists what is missing, checks capacity, drafts
  the questions, and gives a provisional take / decline.
- **event-quote**: "připrav nabídku", "host chce slevu". The offer with
  every number traced, a separate internal calculation, revised in place.
- **recipe-costing**: "spočítej recepturu", "kolik nás stojí guláš",
  "jakou cenu dát". Cost per portion at prices actually paid, yields and
  losses, food cost % and a price suggestion with VAT.
- **menu-engineering**: "které jídlo nevydělává", "co vyhodit z lístku".
  Popularity × contribution margin from POS mix and recipe costs, with
  what-if price variants that never overwrite the base.
- **decision-memo**: "porovnej možnosti", "který kávovar koupit", "otevírat
  v pondělí?". Weighted comparison with sensitivity analysis and a memo; it
  recommends, a person decides.

## Chains

| Chain | Steps | Gates |
|---|---|---|
| 1 **event-inquiry-to-quote** | event-inquiry-intake → data-consolidate → recipe-costing → event-quote | questions sent · take / decline · menu & headcount confirmed · offer released |
| 2 **incident-to-corrective-action** | incident-writeup → root-cause | incident approved · guest-facing reply reviewed |
| 3 **morning-venue-pulse** | data-consolidate → daily-closing check → morning-report → publish | none (schedulable) |
| 4 **breakdown-to-morning-report** | equipment-breakdown → morning-report | technician confirms the outage record |
| 5 **incident-to-alternate-supplier** | incident-writeup → root-cause → supplier-sourcing | supplier-caused determination · nothing reaches a supplier unreleased |

## How it keeps you safe

- **Nothing is changed or sent without a yes**, and a yes covers only what
  you saw. Claude drafts; a person sends.
- **No invented numbers.** Every figure is computed in code and listed with
  where it came from. Missing data is shown as missing, never as 0.
- **Freshness is the headline.** Every report starts with how old each source
  is.
- **Staff are never blocked and never accused.** Differences are decomposed
  into concrete causes; personnel matters go to the manager in private.
- **Your data stays yours.** Credentials never enter the conversation; rates
  never appear on anything that leaves the venue.

## What the plugin runs, reads and writes

- **Runs** no code of its own; the plugin is text only. Where a figure has to
  be computed from a file, Claude writes a short calculation in your session,
  under that session's own permissions.
- **Reads** the connectors you have enabled, chiefly the Hospodskej connector
  (read-only, one venue at a time), and the files you hand it.
- **Searches the web** only in two places, and only with your request in
  front of it: onboarding (to look up what a named POS or accounting system
  supports) and supplier-sourcing (to find candidate suppliers).
- **Writes** files in your working folder: `venue-setup.md`,
  `venue-rates.local.md` (your private rates), and reports under
  `report-output/`, `pulse-output/`, `objednavky/` (orders) and `poptavky/`
  (supplier requests, event inquiries).
- **Publishes** two dashboards (operations, incident register) only when your
  session has an artifact tool, and only as private pages you choose whether
  to share.
- **Sends nothing.** Emails, supplier requests and guest replies are drafted
  for a person to send. It sets up no schedules on its own; the morning pulse
  runs on a schedule only if you create one.
- **Never asks for credentials** and never puts passwords, tokens or your
  rates into a report.

## About

| | |
|---|---|
| Version | 0.3.0 |
| Skills | 17 atomic + 5 chains |
| Contracts | 13 (`shared/contracts/`) |
| Connectors | Hospodskej (read-only, enabled in connector settings) |
| Output language | Czech |
| Publisher | Hospodskej, https://hospodskej.cz, info@hospodskej.cz |
| License | Apache-2.0 (see `LICENSE` and `NOTICE.md`) |
