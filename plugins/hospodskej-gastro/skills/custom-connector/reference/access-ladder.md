# The seven-rung access ladder

Work down it in order. **Stop at the highest rung that works, and say what
the venue gave up by not being one rung higher.** Never skip a rung without
saying why: a screen scraper on a POS back office is the wrong answer when the
data already arrives through the Hospodskej connector and nobody checked.

| Rung | Path | Freshness | Build cost | Who maintains it | The catch |
|---|---|---|---|---|---|
| 1 | Vendor MCP already exists | Live | None, setup only | The vendor | You inherit its scope exactly, limits included |
| 2 | Community or third-party MCP | Live | Low: evaluate, wire | Nobody, unless forked | You own it the day it breaks; it sees the venue's sales |
| 3 | Documented API, scoped wrapper | Live | Medium | Whoever deploys it | API access may be a paid tariff or a dealer favour; rate limits; deprecation |
| 4 | Read-only database view or replica | Near-live | Medium | The deployer and the POS dealer | Schema changes break it silently; may void support |
| 5 | Zapier / Make bridge | Minutes (polled) | Low | The bridge vendor and the venue | Only the triggers it exposes; per-task cost; another processor in the data path |
| 6 | Screen automation | Varies | High | Someone, constantly | Breaks on any UI change or MFA; often against the terms |
| 7 | Scheduled export contract | The export cadence | Low | The venue's dealer, accountant or manager | Not live; stops silently |

**One crossover:** bulk history skips rungs 5 and 6 and goes to 7. A year of
bills through Make is slow, expensive and pointless when the POS already
exports a daily CSV. **Rung 5 for events** ("new reservation", "new invoice
email"), **rung 7 for volume**.

## What the skill delivers, and what a person does

**A Claude skill produces artifacts. It does not stand up and host
infrastructure.**

| Rung | The skill produces | A person does |
|---|---|---|
| 1 | The finding, the plan or tariff check, setup steps from the vendor's own docs, a test call once connected | The owner or admin enables it in the connector settings |
| 2 | The evaluation below, a recommendation, setup steps | The owner or an engineer installs it |
| 3 | The API assessment, the scoped surface, wrapper code, the field mapping, deployment notes | An engineer reviews, deploys and hosts it |
| 4 | The `CREATE VIEW` draft, the mapping, the access request for the dealer | The POS dealer or DBA creates the view and a read-only login |
| 5 | The scenario spec: trigger, filter, action, mapping, destination, cost at the venue's volume | The manager builds it in the bridge's UI |
| 6 | A recommendation against it, with reasons | Nothing, preferably |
| 7 | The complete export spec (template in `known-systems.md`) | The dealer, accountant or manager schedules the export |

## Rung 1: a vendor MCP

**Check whether the vendor publishes one, on the vendor's own site or docs.**
No POS, accounting or terminal vendor is recorded in this plugin as publishing
an MCP; never claim one without a source opened in this run. For Hospodskej's
own data, the Hospodskej connector is the vendor MCP: read-only, one venue,
enabled by the owner in Claude's connector settings. Repercussion of landing
here: none, beyond what the vendor's MCP does not expose; name that.

## Rung 2: a community MCP

**Search for it with the tools the session has; do not tell the venue to.**
Report hits marked *community, unverified*. No search tool: the rung is *not
checked*, with the reason, and the ladder moves on in the same turn. Before
recommending one, answer each, writing *nenalezeno* where the listing is silent:

| Check | Why |
|---|---|
| Publisher, maintainer, last change | A stale server is a fork you now own |
| Licence and what it depends on | A free MCP that needs a paid driver is not free |
| Transport (local or remote) and who hosts it | Decides who sees the venue's sales |
| Read-only enforced at the credential | A README's "read-only" is not enforcement |
| What it requests and where it sends data | Anything phoning elsewhere is out |
| Who reviews security, as a role | Named before it is wired |

## Rung 3: documented API, scoped wrapper

Usual for cloud POS and cloud accounting. Check, before committing:

1. **Does the venue's tariff include API access, and who issues the key?** In
   Czech gastro the POS is often run by a local dealer who holds the admin
   rights; finding that out late costs a week.
2. **Rate limits against the volume**: a Friday night's bills, not a Tuesday's.
3. **Auth and token lifetime**, and who renews it.

Build only the entities the scoped need names. Repercussion: someone now
maintains an integration; vendor changes arrive without warning.

## Rung 4: read-only database view or replica

For POS software running on a PC or server in the venue (the HARSYS pattern:
a local database, no cloud API). **Never the live till database directly,
never during service**: a heavy query at 19:30 on a Friday can freeze the till
while guests wait to pay. A read-only view or a replica, created by the
dealer, behind a dedicated read-only login. **Decline direct access with the
`CREATE VIEW` draft in the same reply**, scoped to the needed columns, each
commented with the venue-dataset field it maps to. Repercussions: a POS update
changes the schema and the view returns wrong or nothing without an error; some
vendors treat schema access as voiding support, which is the venue's call.

## Rung 5: Zapier or Make

When the system exposes triggers there but no reachable API. Say before
building: a paid plan, priced per task; only the fields the integration
exposes; minutes of polling latency; **another data processor in the path**.
Reservations carry guests' names and phone numbers, so that is a GDPR
processor question for the owner, not a technical detail.

## Rung 6: screen automation

Named for completeness and **recommended against**: it breaks on any redesign,
session timeout or MFA prompt, bank portals especially, and vendor terms often
forbid it. Only with the owner's explicit, informed acceptance of the fragility
and confirmation that the terms allow it.

## Rung 7: scheduled export contract

**The floor that always works.** Almost every POS already exports a daily
bill list for somebody's spreadsheet, and every accountant can export the
month. The spec is complete enough to hand over without a follow-up call (see
`known-systems.md`). Repercussions: freshness is capped by the cadence, so say
which skills that limits (a nightly export is fine for `morning-report`, not
for a mid-service question); and an export **stops silently**, which is why
`data-consolidate`'s freshness check is mandatory and the spec names its owner
as a role.
