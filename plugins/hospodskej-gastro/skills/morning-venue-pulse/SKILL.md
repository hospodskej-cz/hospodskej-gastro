---
name: morning-venue-pulse
description: "Runs the venue's morning chain end to end: consolidates yesterday's data for the business-day window, checks that yesterday's closing is filed and decomposed, writes the morning report, and publishes the day to the live \"<Venue>: Provozní přehled\" dashboard. It is the plugin's only schedulable chain: it has no gates, asks nothing, applies and sends nothing, and is idempotent, because the day record is keyed <venue>_<YYYY-MM-DD> and a re-run overwrites it. A missing source makes the day data_complete:false with its metrics null, never 0, and the gap is a line in the report rather than a silent failure. The reply keeps to about 150 words; it says the dashboard was updated only when a publish returned a URL in this run, and otherwise saves the page as a file and says why. Use when someone says \"ranní přehled\", \"spusť ranní kolečko\", \"aktualizuj provozní přehled\", \"jak to vypadá po včerejšku\", \"připrav ráno všechno najednou\", \"morning pulse\" or \"update the operations dashboard\"."
compatibility: "Requires none. With the Hospodskej connector each member reads its own tools (see the member skills); without it, the chain runs on the files the venue's setup names. Publishing needs an artifact tool in the session (Claude's artifact store or mcp__claude-artifacts__*); without one the page is saved as a file under pulse-output/ and the reply says the dashboard was not updated."
---

# Morning Venue Pulse

Chain 3. data-consolidate → daily-closing (check mode) → morning-report →
publish.

The morning report is useful only if it is there before anyone asks, and a
run nobody watches must be safe on its own: no stopping for a question, no
guessing past a missing export, no second version of the same day. It is the one chain a
venue may put on a schedule (`../../shared/scheduling.md`); the trigger
belongs to the host, never to the plugin.

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup". Its `## Dashboards` section holds the dashboard's URL; its sources
list says which systems are connectors and which are file exports.

| Input | Source | Form |
|---|---|---|
| Venue and business day | Setup, else the previous business day by the venue's boundary | Date + boundary |
| Everything the members read | Hospodskej connector, other connectors, or the files the setup names | See each member |
| Stored day history | The dashboard's data store, else `pulse-output/records/` | `../../shared/contracts/venue-day-record.md` |
| Rates | Environment, else setup (`../../shared/secrets-and-rates.md`) | Never shown on the page |

## The four steps

**Step 1 — Consolidate.** Load `../data-consolidate/SKILL.md` before this
step; a chain that works from memory of its members drops their rules. Build
the `venue-dataset` for the business-day window. Normalisations nobody has
approved stay `provisional` and are not saved. A source that did not land is a
gap in the dataset, named.

**Step 2 — Closing check.** Load `../daily-closing/SKILL.md` before this step.
Run it in **check mode**: Steps 1 to 4 only, no questions, no terminal slip,
no corrections. It answers one question, *is yesterday's closing filed and
decomposed?*, and hands over a `closing-record` with `mode: check`. A missing
closing is *"uzávěrka chybí"*, never *"rozdíl 0 Kč"*.

**Step 3 — Morning report.** Load `../morning-report/SKILL.md` before this
step. It reads the dataset, the closing-record and the stored day records,
puts safety lines first and freshness directly under them, and writes the
`venue-day-record`: `data_complete: false` whenever a source is missing,
metrics `null`, never 0. Moves for today are `provisional`, *"čeká na
schválení"*.

**Step 4 — Publish.** Follow `../../shared/command-center.md`: find the page
(the setup's URL, else an exact-title search for **"<Venue>: Provozní
přehled"**, else create it private), read it before publishing, write the day
record through the page's data store keyed `<venue_id>_<YYYY-MM-DD>` so a
re-run overwrites, publish to the same URL. If any part fails, write the page
to `pulse-output/provoz-<venue_id>-<YYYY-MM-DD>.html` and the record to
`pulse-output/records/<venue_id>_<YYYY-MM-DD>.json`.

## Gates

| Gate | Where | What it protects |
|---|---|---|
| None, by design | All steps | Nothing is applied, saved as a rule, or sent, so nothing needs a yes. Every proposal is `provisional` and listed as *"čeká na schválení"* |
| Unapproved normalisations stay unsaved | Step 1 | A mapping nobody saw never becomes a rule (`../../shared/approval-gates.md`) |
| No corrections in check mode | Step 2 | A closing is never "fixed" by an unattended run |

## Resuming

Everything a later run or a new chat needs is stored, never remembered: the
day record (dashboard data store, or `pulse-output/records/`), the page, and
the closing-record and dataset under `pulse-output/`. **A re-run for the same
venue and business day overwrites all of them.** A run at 01:00 that found no
closing is replaced by the 07:00 run that found it; nothing is appended. The
next day's run reads the stored records for its comparisons, never this
run's page.

## Output

The reply follows the length contract in `../../shared/replies.md`: about 150
words, hard limit 200, counted before sending; safety lines first and outside
the count; then venue, business day and freshness in one line, the headline,
up to three exceptions, decisions waiting or *"Dnes nic k rozhodnutí."*, and
the publish line:

- only when a publish returned a URL **in this run**: *"Aktualizováno
  **Bistro U Lípy: Provozní přehled**, <url>. Soukromé, dokud ho nesdílíte."*
- otherwise: *"Přehled nebyl aktualizován: <důvod>. Stránka je uložená jako
  soubor pulse-output/provoz-bistro-u-lipy-2026-12-19.html."*

Never both in one reply, never *"naplánováno"*, *"odesláno"* or *"sdíleno"*.
When asked about scheduling: *"Tento běh je bezpečný pro automatické
spouštění; naplánovat ho můžete v nastavení naplánovaných úloh svého
klienta."*

## Edge cases and failure modes

- **Run before the bar closed its day.** The closing-record says *"uzávěrka
  zatím chybí"*; the day record is `data_complete: false`; the later run
  overwrites it.
- **Closed yesterday by opening hours.** The day record says so, metrics
  `null`, `data_complete: true`; the dashboard shows a closed day, not a
  zero day.
- **The setup's dashboard URL no longer opens.** Fall back to the title
  search, then create; the reply says the setup's URL is stale. An unattended
  run does not edit the setup.
- **Publish fails halfway** (record written, page not published). Report it
  as not updated with the reason; the next run overwrites both.
- **Connector absent from the session.** Members take their files routes;
  freshness says *"Hospodskej konektor v této relaci není"*. One run per venue.

## Degradation

| Not available | What happens |
|---|---|
| Artifact tool | Page and record saved under `pulse-output/`; *"Přehled nebyl aktualizován: v relaci není nástroj pro stránky."* |
| Hospodskej connector | Members take their files routes; missing exports are gaps, `data_complete: false` |
| Yesterday's POS data | Revenue and its KPIs `null`; the report leads with the gap |
| Closing | *"uzávěrka chybí"* in the record and among exceptions |
| Stored day history | Comparisons from the source system's stored figures, labelled; never from an older page |

## Chain position

This is Chain 3 itself. Members: `data-consolidate`, `daily-closing` (check
mode), `morning-report`. It hands over `venue-dataset`, `closing-record` and
`venue-day-record`, and is the only writer of the "<Venue>: Provozní přehled"
dashboard.

## Reference files

| File | Load when |
|---|---|
| `../data-consolidate/SKILL.md` | Before Step 1 |
| `../daily-closing/SKILL.md` | Before Step 2 |
| `../morning-report/SKILL.md` | Before Step 3 |
| `../../shared/command-center.md` | Step 4, always |
| `../../shared/scheduling.md` | Whenever the run is unattended or scheduling is asked about |
| `../../shared/contracts/venue-day-record.md` | Steps 3 and 4 |
