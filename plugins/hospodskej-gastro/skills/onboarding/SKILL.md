---
name: onboarding
description: "Sets the plugin up for one restaurant, café or bar, asking a manager or owner one question at a time and never blocking on an unknown. Asks which POS, accounting, card terminal and reservation systems the venue uses without offering product names, tests the Hospodskej connector with one get_restaurant_info call, and reads the venue's own documents so it asks only what they leave out. Confirms export files one at a time, asks the business-day boundary directly and checks one bill's time across two sources, then captures stations, suppliers keyed by IČO, the HACCP plan's location, real templates, event capacity, and rates kept off the shareable setup page. Writes the profile only on a later explicit yes and ends with the gaps list naming every skill each missing item limits. Use when someone says \"nastav nám podnik\", \"začneme\", \"co všechno potřebuješ vědět\", \"změnila se otevírací doba\", \"přidali jsme provozovnu\", \"změň sazbu\", \"set us up\" or \"reconfigure\"."
compatibility: "Requires none. When the Hospodskej connector's tools exist it calls get_restaurant_info once (live only if it returns), and later list_suppliers, list_cancelled_pos_bills (clock check) and search_wiki / get_wiki_article (to find the HACCP plan); without it every fact is asked or read from the manager's documents and files. Writes the setup to a private page \"Nastavení podniku: <venue>\" or venue-setup.md, and confirmed rates to a separate private \"Sazby podniku: <venue>\" page or venue-rates.local.md."
---

# Onboarding

Every configurable value in this plugin has its home here, and no skill
hard-codes one. Get the business-day boundary wrong and a bar's Friday after
midnight lands on Saturday in every report that follows. Record suppliers by
name only and `Makro Cash & Carry ČR s.r.o.` and `MAKRO` become two suppliers,
so a doubled invoice slips through. Skip the template and the event offer goes
out in a format the venue never used.

**Who is answering.** A venue manager or owner between two services, not IT.
**Hand-hold, don't interrogate**: say what each step is for before asking, read
what the venue can hand over before asking what it cannot, and turn every
question a document already answered into *confirm or correct*, naming the
file. **"Nevím, musel bych se zeptat" is a complete answer.**

**Setup never blocks.** Every step can be deferred; a deferred item goes on the
gaps list with the skills it limits, and the run completes.

**Quick start**

```
→ 1  Systems, one open question per area; test the Hospodskej connector
→ 2  Bulk document drop; classify first, read deep second
→ 3  Export files, confirmed one at a time
→ 4  Opening hours, the business-day boundary asked directly, the clock check
→ 5  Stations and equipment
→ 6  Suppliers by IČO, delivery days, cut-offs; the order template
→ 7  Where the HACCP plan and SOPs live, and their versions
→ 8  Events: one real offer, spaces and capacity
→ 9  Commercial rates, privately
→ 10 Draft shown; written only after a later yes; the gaps list
→ 11 Connector options for systems with no connector, reported only
```

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, Venue setup).
An existing page or file makes this a reconfigure: start from it.

| Input | Source | Form |
|---|---|---|
| Systems in use | The manager | Conversation |
| Hours, capacity, stations, suppliers | `get_restaurant_info` when live | Connector text, confirmed per item |
| Suppliers | `list_suppliers` (no IČO); invoices for the IČO | Connector; PDF, ISDOC, photo |
| Documents | The manager's bulk drop | PDF, DOCX, XLSX, photo |
| Export files | The export folder, or files dragged in | CSV, XLSX |
| Business-day boundary | The manager, asked directly | Conversation |
| Rates | Environment variables, else the manager | Per `../../shared/secrets-and-rates.md` |

## Workflow

### Step 1 — Systems interview and connector test

**One open question per area, no product named first**: POS, accounting, card
terminal, reservations, how orders reach suppliers, and whether the venue uses
Hospodskej. Examples read as the plugin's preference; the manager types what
they run, and any answer, a paper book included, is accepted. Wording:
`reference/interview.md`.

**A connector is live only when its tools exist in this session and return.**
If they exist, call `get_restaurant_info` once and report which profile cards
came back (hours, capacity, stations, suppliers); *"Provozovna zatím nemá
vyplněnou žádnou kartu"* means live but empty. No tools: *"Hospodskej konektor
v této relaci není"*; the owner enables it in Claude's connector settings.
**No business data is pulled here**, and nothing is connected: *"Nic jsem
nepřipojoval; konektor zapíná majitel účtu."*

**A system with no connector gets one line**: *"Pro Pohodu tu konektor není.
Zatím pojedeme z exportu, možnosti napojení probereme na konci."* No search or
setup steps until Step 11. A POS Hospodskej integrates is recorded `přes
Hospodskej`, verified later by data. States: `reference/setup-profile.md`.

### Step 2 — Bulk document drop

**Name the exact documents, grouped, and mark what a live connector already
covers** *(přeskočte, receptury jsou v Hospodském)*: supplier price lists or
recent invoices, menu and drinks list, recipes, HACCP plan, sanitation SOPs,
allergen matrix, supplier list, one real event offer, one real order.

- **Classify first, deep-read second**: a first page or header row first; only
  a file that routes to a step is read in full.
- **Vytěženo není potvrzeno.** A mined value shows as *"z <soubor>,
  nepotvrzeno"* until confirmed in its own step. The boundary is asked in Step 4
  whatever a document says. A rate found in a file goes only into Step 9's draft.
- **An unidentifiable file** goes on the gaps list by name. **Employee
  documents** are set aside unread, with one line saying so.
- **Re-runnable**: "tady je ještě něco" covers the new files only.

### Step 3 — Export folder and files

**Every file is confirmed one at a time, never as a table to approve**: a file
identified wrong is worse than one not identified, because it will be joined.
Record cadence and window only for confirmed files. A file dragged into the chat
is valid, recorded `ručně, ne pravidelně`, with one line: the morning pulse needs
a scheduled export or a connector. **A missing expected source gets its export
spec in this run**, from the template in
`../custom-connector/reference/known-systems.md`.

### Step 4 — Business day and opening hours

**Ask the boundary as its own direct question, in the venue's terms, even when
the answer looks obvious**: *"Když v pátek prodáte pivo v půl druhé ráno, patří
do pátku, nebo do soboty?"* Then hours per weekday and season, after-midnight
sales, closings, drawers and terminals, payment methods (stravenkové karty,
poukazy) and where tips go. For a Hospodskej venue, ask whether the app's
`day_transition_hour` matches; the connector does not show it.

**Then the clock check**: one bill seen in the POS export and in the closing or
the connector must agree on time. The result is reported, zero included, and a
skew is recorded even if the manager insists the clock is right. Procedure:
`reference/business-day-and-time.md`.

### Step 5 — Stations and equipment

**Capture what stops service when it fails**, per station: espresso machine,
dishwasher, combi oven, cold room, tap lines. Kind, make and model if known,
the service firm and the role to call; where the gas, water and main breaker
shut-offs are. Bar: tap count, line cleaning, and a keg yield only if the venue
measured one. Without this, `equipment-breakdown` starts from zero.

### Step 6 — Suppliers

**IČO is the supplier's key, read from an invoice, never typed from memory.**
Then delivery days, order cut-off (*"den předem do 12:00"*), channel, contact
role (not a private phone number), packaging deposits (kegs, crates, CO2). The
main five, one at a time; the rest on the gaps list. One real order the venue
sent becomes the order template, never a generic one.

### Step 7 — Food-safety documents

**Record where the HACCP plan and SOPs live, their version or date, and who
keeps them, as a role.** With the connector live, `search_wiki` may find them.
A limit read from the plan is recorded with its document and version
(*"chladnička ≤ 5 °C, HACCP v3, kap. 4"*), never from memory. Without a plan,
incident skills mark requirements `requirement_not_located`.

### Step 8 — Events: template and capacity

**One real event offer the venue sent**, guest name blacked out, becomes the
template; never a generic version. Then each space (seated, standing, which
combine, seasonal limits), how many plates the kitchen can send at once for a
buffet, and the guest terms (deposit, cancellation, minimum spend, dortovné,
korkovné). Those go on offers, so they live on the setup page, not with rates.

### Step 9 — Commercial rates

**Before asking, say where the numbers go**: a private rates page, never the
shareable setup page, never a guest offer. Check each `GASTRO_*` variable by name
without printing it; one that is set is not asked. Ask the rest once: loaded
labour rate, food and beverage cost targets, event margin rules in plain words,
outage cost per hour, stale-inquiry days, and who confirms. **Shown back once**,
in the draft section *"Sazby: interní, zkontrolujte před ano"*; after the write,
confirmed by name, not value. Unknown: a labelled placeholder on the gaps list.
**A pasted credential is refused** per `../../shared/secrets-and-rates.md`, never
repeated in any part.

### Step 10 — Write the profile, then the gaps list

**Two turns, never one.** The turn that first shows the full `## Venue context`
draft ends with a plain ask for a yes; it is written only in a later turn, after
an explicit yes with the draft on screen. "Nastav nám podnik", "pokračuj" and
"použij, co máš" started the work; they approve no draft nobody had seen.

Write the setup and rates pages per `reference/setup-profile.md`. The ask offers
*"ano"* (private pages and files) or *"ano, jen soubor"*. Nothing writable: print
both and say so. The approver is asked, never taken from the account.

**Then the gaps list, the most useful output of this skill**: every missing
item, every skill the degradation map lists for it, and how each degrades.
Never only the most affected skill.

### Step 11 — Connector options

**Once, after the gaps list, for every named system without a connector**: its
row in `../custom-connector/reference/known-systems.md`; whether the vendor
publishes an MCP or API, checked on the vendor's own site where web search
exists, else *"ověřte u dodavatele"*; what `custom-connector` would need. One
table: *Systém · Co existuje · Cesta · Další krok*. **Onboarding reports
options; it never connects** and takes no credential. "Později" ends the step;
each system stays on the gaps list as *možnosti napojení neprobrány*.

### Reconfigure

**Touch only what changed, show current against proposed, never wipe
unrelated config.**

- *"Změnila se otevírací doba"*: Step 4 for the named days only.
- *"Přidali jsme provozovnu"*: a new page for the new venue; values inherited
  only after the manager confirms each group; the Hospodskej connector needs its
  own connection for that venue.
- *"Změň sazbu"*: Step 9 for the named rates only, writing only `### Sazby` and
  the rates page. A rate set in the environment changes there; say so by name.
- *"Tady je víc dokumentů"*: Step 2 over the new files, then the steps they feed.

## Approval gates

Per `../../shared/approval-gates.md`: shown before written, written on a later
yes; current against proposed on a re-run; files confirmed one at a time;
nothing connected for anyone; credentials refused, never repeated; a typed rate
shown once, in the draft (check the reply before sending); the approver asked,
else `not given`.

## Output

Per `../../shared/replies.md`:

- **`## Venue context`** on "Nastavení podniku: <venue>" or `venue-setup.md`;
  rates by state only. **`## Venue rates`** on "Sazby podniku: <venue>" or
  `venue-rates.local.md`. Layout: `reference/setup-profile.md`.
- **The setup summary** in the reply: what is configured, what the connector
  returned for this venue, one line per document read and what it supplied.
- **The business-day report**: boundary, hours, closings, clock-check result.
- **The gaps list** and **the connector options table**.
- *"Uloženo"* only after a write returned success.

## Edge cases and failure modes

- **A system the plugin never heard of**: accepted, files for now, a Step 11 row.
- **A document or `get_restaurant_info` contradicts the manager**: the manager
  wins; named once, with a note to update the card in the Hospodskej app.
- **Open past midnight, `day_transition_hour` still 0 in Hospodskej**: the
  answered boundary is used, and the app's own reports are said to split nights
  until it is changed there.
- **A bar till and a restaurant till**: one business day, several closings.
- **Seasonal venue**: hours and capacity per season, never averaged.
- **The manager stops halfway**: what was confirmed is written on a yes; the
  rest is the gaps list, resumable.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Every fact asked or read from documents; nothing reported as tested |
| Profile cards in `get_restaurant_info` | Live but empty; facts asked |
| Documents | Each step asked directly |
| Artifact tool | Setup and rates written as files, said |
| Any file writing | Both blocks printed for the manager to keep; *"Neuloženo"* |
| Web search | Step 11 gives the known-systems row and *"ověřte u dodavatele"* |

## Chain position

**Not part of a chain**; every chain reads what it writes. It hands over no
contract record: it writes the `## Venue context` block every skill finds
through `../../shared/gastro-domain.md` (Venue setup), and the private rates
block `../../shared/secrets-and-rates.md` resolves.

## Reference files

| File | Load when |
|---|---|
| `reference/interview.md` | Any step: its questions, one at a time |
| `reference/business-day-and-time.md` | Step 4, always |
| `reference/setup-profile.md` | Step 10 and any reconfigure: layout, where it lives, the degradation map |
| `../custom-connector/reference/known-systems.md` | Steps 3 and 11: export spec template, systems table |
| `../../shared/secrets-and-rates.md` | Step 9, and whenever a credential appears |
| `../../shared/approval-gates.md` | Steps 3 and 10 |
