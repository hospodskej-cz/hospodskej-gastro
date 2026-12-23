---
name: onboarding
description: "Sets the plugin up for one restaurant, café or bar, asking a manager or owner one question at a time and never blocking on an unknown. Asks which POS, accounting, card terminal and reservation systems the venue uses without offering product names, tests the Hospodskej connector with one get_restaurant_info call, and reads the venue's own documents so it asks only what they leave out. Confirms export files one at a time, asks the business-day boundary directly and checks one bill's time across two sources, then captures stations, suppliers keyed by IČO, the HACCP plan's location, real templates, event capacity, and rates kept off the shareable setup page. Writes the profile only on a later explicit yes and ends with the gaps list naming every skill each missing item limits. Use when someone says \"nastav nám podnik\", \"začneme\", \"co všechno potřebuješ vědět\", \"změnila se otevírací doba\", \"přidali jsme provozovnu\", \"změň sazbu\", \"set us up\" or \"reconfigure\"."
compatibility: "Requires none. When the Hospodskej connector's tools exist it calls get_restaurant_info once (live only if it returns), and later list_suppliers, list_cancelled_pos_bills (clock check) and search_wiki / get_wiki_article (to find the HACCP plan); without it every fact is asked or read from the manager's documents and files. Writes the setup to a private page \"Nastavení podniku: <venue>\" or venue-setup.md, and confirmed rates to a separate private \"Sazby podniku: <venue>\" page or venue-rates.local.md."
---

# Onboarding

Every configurable value in this plugin has its home here; no skill hard-codes
one.

**Hand-hold, don't interrogate.** A manager or owner answers between two services:
say what each step is for before asking, read what the venue can hand over first,
and turn every question a document already answered into *confirm or correct*,
naming the file.

**Setup never blocks.** Every step can be deferred; a deferred item goes on the
gaps list with the skills it limits, and the run completes.

**Quick start**

```
systems → documents → exports → business day → stations → suppliers → HACCP →
events → rates → draft, yes, saved → gaps list → connector options
```

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, Venue setup). An
existing page or file makes this a reconfigure: start from it.

| Input | Source |
|---|---|
| Hours, capacity, stations, suppliers | `get_restaurant_info` when live, confirmed per item |
| Suppliers | `list_suppliers` (no IČO); invoices for the IČO |
| Documents, export files | The manager's bulk drop; the export folder |
| Everything else | The manager, with the questions in `reference/interview.md` |

## Workflow

### Step 1 — Systems interview and connector test

**One open question per area, no product named first** (`reference/interview.md`).
Any answer, a paper book included, is accepted.

If the Hospodskej connector's tools exist, call `get_restaurant_info` once and
report which profile cards came back; *"Provozovna zatím nemá vyplněnou žádnou
kartu"* means live but empty. No return, not live (`../../shared/connectors.md`).
**No business data is pulled here**, and nothing is connected: *"Nic jsem
nepřipojoval; konektor zapíná majitel účtu."*

**A system with no connector gets one line**, no search or setup steps until Step
11. A POS Hospodskej integrates is recorded `přes Hospodskej`, verified later by
data.

### Step 2 — Bulk document drop

**Name the exact documents, grouped, and mark what a live connector already
covers.**

- **Classify first, deep-read second**: a first page or header row first; only a
  file that routes to a step is read in full.
- **Vytěženo není potvrzeno.** A mined value shows as *"z <soubor>, nepotvrzeno"*
  until confirmed in its own step. A rate found in a file goes only into Step 9's
  draft.
- **An unidentifiable file** goes on the gaps list by name. **Employee documents**
  are set aside unread, with one line saying so.

### Step 3 — Export folder and files

**Every file is confirmed one at a time, never as a table to approve.** Record
cadence and window only for confirmed files. A file dragged into the chat is
valid, recorded `ručně, ne pravidelně`, with one line: the morning pulse needs a
scheduled export or a connector. **A missing expected source gets its export spec
in this run**, from the template in
`../custom-connector/reference/known-systems.md`.

### Step 4 — Business day and opening hours

**Ask the boundary as its own direct question, even when the answer looks obvious
or a document states it.** Then hours, after-midnight sales, closings, payment
methods, `day_transition_hour` for a Hospodskej venue, and the clock check:
`reference/business-day-and-time.md`.

### Step 5 — Stations and equipment

**Capture what stops service when it fails**, per station: kind, make and model if
known, the service firm and the role to call; where the gas, water and main
breaker shut-offs are. Bar: taps, line cleaning, and a keg yield only if the venue
measured one.

### Step 6 — Suppliers

**IČO is the supplier's key, read from an invoice, never typed from memory.** Then
delivery days, order cut-off, channel, contact role (not a private phone number),
packaging deposits. The main five, one at a time; the rest on the gaps list. One
real order the venue sent becomes the order template, never a generic one.

### Step 7 — Food-safety documents

**Record where the HACCP plan and SOPs live, their version or date, and who keeps
them, as a role.** With the connector live, `search_wiki` may find them. A limit
read from the plan is recorded with its document and version (*"chladnička ≤ 5 °C,
HACCP v3, kap. 4"*), never from memory. Without a plan, incident skills mark
requirements `requirement_not_located`.

### Step 8 — Events: template and capacity

**One real event offer the venue sent**, guest name blacked out, becomes the
template; never a generic version. Then each space and its seasonal limits, how
many plates the kitchen can send at once, and the guest terms, which go on offers
and so live on the setup page, not with rates.

### Step 9 — Commercial rates

**Before asking, say where the numbers go**: a private rates page, never the
shareable setup page, never a guest offer. Check each rate key by name without
printing it; one that is set is not asked. Ask the rest once, and who confirms.
**Shown back once**, in the draft section *"Sazby: interní, zkontrolujte před
ano"*; after the write, confirmed by name, not value. Unknown: a labelled
placeholder on the gaps list. **A pasted credential is refused** per
`../../shared/secrets-and-rates.md`.

### Step 10 — Write the profile, then the gaps list

**Two turns, never one** (`../../shared/approval-gates.md`). The turn that first
shows the full `## Venue context` draft ends with a plain ask for a yes; it is
written only in a later turn, after an explicit yes.

**Then the gaps list, the most useful output of this skill**: every missing item,
every skill the degradation map lists for it, never only the most affected one,
and how each degrades.

### Step 11 — Connector options

**Once, after the gaps list, for every named system without a connector**: its
route in `../custom-connector/reference/known-systems.md`; whether the vendor
publishes an MCP or API, checked on the vendor's own site where web search exists,
else *"ověřte u dodavatele"*; what `custom-connector` would need. One table:
*Systém · Co existuje · Cesta · Další krok*. **Onboarding reports options; it
never connects** and takes no credential. "Později" ends the step; each system
stays on the gaps list as *možnosti napojení neprobrány*.

### Reconfigure

**Touch only what changed, show current against proposed, never wipe unrelated
config.**

- *"Změnila se otevírací doba"*: Step 4 for the named days only.
- *"Přidali jsme provozovnu"*: a new page and its own Hospodskej connection;
  values inherited only after the manager confirms each group.
- *"Změň sazbu"*: Step 9 for the named rates only, writing only `### Sazby` and
  the rates page.
- *"Tady je víc dokumentů"*: Step 2 over the new files, then the steps they feed.

## Approval gates

Per `../../shared/approval-gates.md`, at Steps 3, 9 and 10. Check the reply before
sending: a typed rate appears once, in the draft.

## Output

Per `../../shared/replies.md`:

- **`## Venue context`** (rates by state only) and **`## Venue rates`**, stored
  per `reference/setup-profile.md`.
- **In the reply**: what is configured, the clock-check result included; what the
  connector returned and each document supplied; the gaps list; the connector
  options table.

## Edge cases and failure modes

- **A document or `get_restaurant_info` contradicts the manager**: the manager
  wins; named once, with a note to update the card in the Hospodskej app.
- **The manager stops halfway**: what was confirmed is written on a yes; the rest
  is the gaps list, resumable.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector, profile cards, documents | The facts are asked; nothing reported as tested |
| Artifact tool | Setup and rates written as files, said |
| Any file writing | Both blocks printed for the manager to keep; *"Neuloženo"* |

## Chain position

**Not part of a chain**; every chain reads what it writes.

## Reference files

| File | Load when |
|---|---|
| `reference/interview.md` | Any step: its questions |
| `reference/business-day-and-time.md` | Step 4, always |
| `reference/setup-profile.md` | Step 10 and any reconfigure: layout, states, the degradation map |
