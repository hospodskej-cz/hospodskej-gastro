# The seven-rung access ladder

Work down it in order. **Stop at the highest rung that works, and say what the
venue gave up by not being one rung higher.** Never skip a rung without saying
why.

| Rung | Path | Freshness | Build cost | Who maintains it | The catch |
|---|---|---|---|---|---|
| 1 | Vendor MCP already exists | Live | None, setup only | The vendor | You inherit its scope exactly, limits included |
| 2 | Community or third-party MCP | Live | Low | Nobody, unless forked | It breaks on you; it sees the venue's sales |
| 3 | Documented API, scoped wrapper | Live | Medium | Whoever deploys it | May need a paid tariff; rate limits; deprecation without warning |
| 4 | Read-only database view or replica | Near-live | Medium | The deployer and the POS dealer | Schema changes break it silently; may void support |
| 5 | Zapier / Make bridge | Minutes (polled) | Low | The bridge vendor and the venue | Only the triggers and fields it exposes; paid per task; another processor in the data path |
| 6 | Screen automation | Varies | High | Someone, constantly | Breaks on any redesign, session timeout or MFA; often against the terms |
| 7 | Scheduled export contract | The export cadence | Low | The venue's dealer, accountant or manager | Not live; stops silently |

**One crossover:** bulk history skips rungs 5 and 6 and goes to 7. **Rung 5 for
events** ("new reservation", "new invoice email"), **rung 7 for volume**.

## What the skill delivers, and what a person does

| Rung | The skill produces | A person does |
|---|---|---|
| 1 | Tariff check, setup steps from the vendor's own docs, a test call once connected | The owner or admin enables it in the connector settings |
| 2 | The evaluation below, a recommendation, setup steps | The owner or an engineer installs it |
| 3 | API assessment, scoped surface, wrapper code, field mapping, deployment notes | An engineer reviews, deploys and hosts it |
| 4 | `CREATE VIEW` draft, field mapping, access request | The POS dealer or DBA creates the view and a read-only login |
| 5 | Scenario spec: trigger, filter, action, mapping, destination, cost at the venue's volume | The manager builds it in the bridge's UI |
| 6 | A recommendation against it, with reasons | Nothing, preferably |
| 7 | The complete export spec (template in `known-systems.md`) | The dealer, accountant or manager schedules it |

## Rung 1: a vendor MCP

**Check whether the vendor publishes one, on the vendor's own site or docs.** No
vendor MCP is recorded in this plugin; never claim one without a source opened in
this run. Name what it does not expose.

## Rung 2: a community MCP

**Search for it with the tools the session has; do not tell the venue to.** Report
hits marked *community, unverified*. Before recommending one, answer each, writing
*nenalezeno* where the listing is silent:

- publisher, maintainer, last change;
- licence and paid dependencies;
- transport and who hosts it, so who sees the venue's sales;
- read-only enforced at the credential, not by a README;
- what it requests and where it sends data: anything phoning elsewhere is out;
- who reviews security, as a role.

## Rung 3: documented API, scoped wrapper

Usual for cloud POS and cloud accounting. Check, before committing:

1. **Does the venue's tariff include API access, and who issues the key?** Often a
   local dealer.
2. **Rate limits against the volume**: a Friday night's bills, not a Tuesday's.
3. **Auth and token lifetime**, and who renews it.

## Rung 4: read-only database view or replica

For POS software running on a PC or server in the venue (HARSYS, for example).
**Never the live till database directly, never during service**: a heavy query can
freeze the till while guests wait to pay. A read-only view or a replica, created
by the dealer, behind a dedicated read-only login, scoped to the needed columns,
each commented with the venue-dataset field it maps to. Whether voided support is
acceptable is the venue's call.

## Rung 5: Zapier or Make

When the system exposes triggers there but no reachable API. State the catches,
and the GDPR question when guest data passes through, before building.

## Rung 6: screen automation

**Recommended against.** Only past the gate in SKILL.md (Approval gates).

## Rung 7: scheduled export contract

**The floor that always works.** Say which skills the cadence limits. Because an
export stops silently, `data-consolidate`'s freshness check is mandatory and the
spec names its owner as a role.
