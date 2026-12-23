---
name: morning-venue-pulse
description: "Runs the venue's morning chain end to end: consolidates yesterday's data for the business-day window, checks that yesterday's closing is filed and decomposed, writes the morning report, and publishes the day to the live \"<Venue>: Provozní přehled\" dashboard. It is the plugin's only schedulable chain: it has no gates, asks nothing, applies and sends nothing, and is idempotent, because the day record is keyed <venue>_<YYYY-MM-DD> and a re-run overwrites it. A missing source makes the day data_complete:false with its metrics null, never 0, and the gap is a line in the report rather than a silent failure. The reply keeps to about 150 words; it says the dashboard was updated only when a publish returned a URL in this run, and otherwise saves the page as a file and says why. Use when someone says \"ranní přehled\", \"spusť ranní kolečko\", \"aktualizuj provozní přehled\", \"jak to vypadá po včerejšku\", \"připrav ráno všechno najednou\", \"morning pulse\" or \"update the operations dashboard\"."
compatibility: "Requires none. With the Hospodskej connector each member reads its own tools (see the member skills); without it, the chain runs on the files the venue's setup names. Publishing needs an artifact tool in the session (Claude's artifact store or mcp__claude-artifacts__*); without one the page is saved as a file under pulse-output/ and the reply says the dashboard was not updated."
---

# Morning Venue Pulse

Chain 3. data-consolidate → daily-closing (check mode) → morning-report →
publish.

A run nobody watches must be safe on its own: no questions, no guessing past a
missing export, no second version of the same day. A venue may schedule it; the
trigger belongs to the host, never to the plugin (`../../shared/scheduling.md`).

## Inputs

**First, find the venue setup** per `../../shared/gastro-domain.md` "Venue
setup". Its `## Dashboards` section holds the dashboard's URL; its sources
list says which systems are connectors and which are file exports.

The day is the previous business day by the venue's boundary. Stored day history
is the dashboard's data store, else `pulse-output/records/`. Each member reads
its own sources; rates are never shown on the page. One run per venue.

## The four steps

Load each member's SKILL.md before its step; a chain that works from memory of
its members drops their rules.

**Step 1 — Consolidate** (`../data-consolidate/SKILL.md`). Build the
`venue-dataset` for the business-day window. Normalisations nobody has approved
stay `provisional` and are not saved. A source that did not land is a named gap.

**Step 2 — Closing check** (`../daily-closing/SKILL.md`) in **check mode**:
Steps 1 to 4 only, no questions, no terminal slip, no corrections. *Is
yesterday's closing filed and decomposed?* It hands over a `closing-record` with
`mode: check`. A missing closing is *"uzávěrka chybí"*, never *"rozdíl 0 Kč"*.

**Step 3 — Morning report** (`../morning-report/SKILL.md`) from the dataset, the
closing-record and the stored day records. It writes the `venue-day-record`:
`data_complete: false` whenever a source is missing, metrics `null`, never 0.

**Step 4 — Publish.** Follow `../../shared/command-center.md` for the page
**"<Venue>: Provozní přehled"**, with the day record keyed
`<venue_id>_<YYYY-MM-DD>`. If any part fails, write the page to
`pulse-output/provoz-<venue_id>-<YYYY-MM-DD>.html` and the record to
`pulse-output/records/<venue_id>_<YYYY-MM-DD>.json`.

## Gates

None, by design: nothing is applied, saved as a rule, or sent, so nothing needs
a yes. Every proposal is `provisional` and listed as *"čeká na schválení"*
(`../../shared/approval-gates.md`).

## Resuming

Everything a later run needs is stored, never remembered: the day record, the
page, and the closing-record and dataset under `pulse-output/`. **A re-run for
the same venue and business day overwrites all of them**; nothing is appended.

## Output

The reply follows the length contract in `../../shared/replies.md` (about 150
words, hard limit 200) and ends with one publish line from
`../../shared/command-center.md`: *"Aktualizováno ..."* only when a publish
returned a URL **in this run**, else *"Přehled nebyl aktualizován: <důvod>."*
with the file's path. Asked about scheduling, answer with the sentence in
`../../shared/scheduling.md`, naming the scheduled-task settings of the user's
client.

## Edge cases and failure modes

- **Closed yesterday by opening hours.** Metrics `null`, `data_complete: true`;
  the dashboard shows a closed day, not a zero day.
- **The setup's dashboard URL no longer opens.** Fall back to the title search,
  then create, and say the setup's URL is stale; an unattended run does not edit
  the setup.
- **Publish fails halfway** (record written, page not). Reported as not updated;
  the next run overwrites both.

## Degradation

| Not available | What happens |
|---|---|
| Artifact tool | Page and record saved under `pulse-output/`; *"Přehled nebyl aktualizován: v relaci není nástroj pro stránky."* |
| Hospodskej connector | Members take their files routes; freshness says *"Hospodskej konektor v této relaci není"* |
| Yesterday's POS data | Revenue and its KPIs `null`; the report leads with the gap |

## Chain position

Chain 3 itself. It hands over `venue-dataset`, `closing-record` and
`venue-day-record`, and is the only writer of the "<Venue>: Provozní přehled"
dashboard.

## Reference files

- The member's `SKILL.md`: before its step.
- `../../shared/command-center.md`: Step 4, always.
- `../../shared/contracts/venue-day-record.md`: Steps 3 and 4.
