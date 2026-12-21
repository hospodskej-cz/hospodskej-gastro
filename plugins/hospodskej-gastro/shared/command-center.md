# Command center pages

Two pages are **live dashboards** that the plugin updates in place. Everything
else is an **offered page**: produced, saved as a file, and handed over.

| Page | Updated by | Keyed by |
|---|---|---|
| **<Venue>: Provozní přehled** (operations) | `morning-venue-pulse` only | `<venue>_<YYYY-MM-DD>` day records |
| **<Venue>: Registr incidentů** (food safety & quality) | `incident-writeup`, `root-cause` | incident id |

## Publishing a live dashboard

When the session has an artifact tool (Claude's artifact store, or
`mcp__claude-artifacts__*`):

1. Find the page: the URL saved in the venue setup under `## Dashboards`, else
   an exact-title search, else create it (private).
2. Read before publishing; write the day record / incident row through the
   page's data store, keyed so a re-run overwrites.
3. Publish to the same URL.
4. Report, only when a publish returned a URL in this run: *"Aktualizováno
   **<Venue>: Provozní přehled**, <url>. Soukromé, dokud ho nesdílíte."*

If any step fails: write the page as a file (`pulse-output/provoz-<venue>-<day>.html`)
and say *"Přehled nebyl aktualizován: <důvod>. Stránka je uložená jako soubor
<cesta>."* Never mix the two in one reply.

## Offered pages

Any other report ends with the offered line: *"Celá stránka je uložená v
<cesta>."* Never "sdíleno", "odesláno", "zveřejněno".

## What the plugin never claims

That a page was shared, posted to a chat, emailed or scheduled. Asked to post
it, hand over the text and say the user does the posting.
