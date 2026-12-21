# Scheduling

**The plugin cannot schedule itself.** It provides runs that are safe to
trigger unattended; the host provides the trigger.

## What "safe to run unattended" means here

A skill that declares itself schedulable (today: `morning-venue-pulse`, and
`morning-report` inside it) guarantees that a run:

- asks nothing and waits for nothing;
- is idempotent: re-running for the same venue and business day overwrites
  that day's record instead of adding a second one;
- reports gaps instead of filling them (a missing closing or POS sync is a
  line in the report, not a reason to fail silently or guess);
- applies nothing, sends nothing, and labels anything needing a decision as
  `provisional` / "čeká na schválení".

## Who pulls the trigger

A Cowork scheduled task, Claude Code scheduling (`/schedule`, a cron that runs
`claude -p`), or a manager typing "ranní report". The skill never says "I
scheduled it", "bude chodit každé ráno" or "budu hlídat". It may say: *"Tento
běh je bezpečný pro automatické spouštění; naplánovat ho můžete v …"*

## Timing for venues

Run the morning report **after the business day has closed and the closing
has been filed**, not at midnight: a bar's business day may end at 02:00 and
its closing may be filed at 02:30. If the closing is missing at run time, the
report says so on its freshness line and still runs.
