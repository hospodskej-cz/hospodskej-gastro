---
name: custom-connector
description: "Gets the plugin reading a venue system that has no connector in the session (a POS, an accounting tool, a card terminal portal, a reservation system) by working down a seven-rung ladder in order: vendor MCP, community MCP, a scoped API wrapper, a read-only database view, a Zapier or Make bridge, screen automation as a last resort, and a scheduled export contract as the floor that always works. For a Hospodskej venue it first checks whether the data already arrives through the Hospodskej connector and says exactly what that connector does and does not serve. It reports the finding before building anything, keeps credentials out of the conversation, maps what it reaches onto the venue-dataset contract with evidence per field, tests on real records before calling anything working, and says up front how it will break. Use when someone says \"napoj naši pokladnu\", \"máme Pohodu\", \"umíš se dostat do Dotykačky?\", \"naše pokladna není podporovaná\", \"connect our POS\" or \"we use Money S3\"."
compatibility: "Requires none of its own. Reads the venue setup and, when the Hospodskej connector is live, makes one get_revenue call for the last business day to confirm POS data is arriving (a day without data means nothing synced, not zero sales); without the connector, Step 2 is answered from the integration table and the manager's word, marked unconfirmed. Searches the web or an MCP registry for rungs 1 and 2 when the session can, else reports them not checked. Produces artifacts (setup instructions, a connection plan, wrapper code, a view definition, a bridge or export spec); deploys nothing and never accepts a credential in conversation."
---

# Custom Connector

**A Claude skill produces artifacts. It does not stand up and host
infrastructure.** A person with the right access performs the privileged step.

**Quick start**

```
identify → already in Hospodskej? → scope → ladder → report the finding →
credentials → build → map → test, register → how it will break
```

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, Venue setup) and
read `### Systémy` and `### Exporty`: what is live, what runs on files.

| Input | Source |
|---|---|
| System identity, the need | The manager; the system's administrator (often the POS dealer, the accountant or the bank) |
| Mapping target | `../../shared/contracts/venue-dataset.md` |
| Vendor docs, MCP registries | Pages opened in this run, if the session has search |

## Workflow

### Step 1 — Identify the system precisely

**Vendor, product, version or tariff, cloud or local, and who administers it.**
"Máme Pohodu" is not enough. Never infer any of it from a login URL; what the
manager does not know goes to the administrator as a labelled question.

### Step 2 — Check whether it already comes through Hospodskej

**Before any ladder work, check the integration table in
`reference/known-systems.md`.** For a system integrated there nothing is built
that the connector serves; the manager connects it in the Hospodskej app. With the
connector live, one `get_revenue` call for the last business day shows whether POS
data arrives; no data means nothing synced, never zero sales.

**Say what the connector serves and what it does not**, the missing bill lines
first:

*"Dotykačka už do Hospodského chodí, takže tržby, storna a odpisy skladu z prodeje
uvidím přes konektor. Řádky jednotlivých účtenek konektor nedává; na rozbor
produktů potřebuju denní export účtenek z pokladny."*

### Step 3 — Scope the need

**One data flow, named, with the skill it unblocks.** "Napoj Pohodu" is unbounded;
"přijaté faktury s řádky za měsíc, aby `recipe-costing` mělo skutečné nákupní
ceny" is buildable. Freshness follows the rung. Never promise live data an export
cannot give.

### Step 4 — Work the ladder, in order

**Do not build before checking what already exists**, per
`reference/access-ladder.md`. **Land on a rung in the same turn, with reasons**;
deferring the choice to the manager is not a landing. **Report each rung by the
call that checked it**: *"Vyhledávání v registru MCP pro Money S3 nic oficiálního
nenašlo"*, only if that search ran; else *nekontrolováno*, with the reason.

### Step 5 — Report the finding before building anything

**The reply leads with the decision**, about 250 words before the comparison:

1. **Recommendation**: the path in plain words, why, what it depends on.
2. **Status, honestly**: nothing is connected; what this run confirmed; each open
   condition (tariff, read-only key, who may schedule the export).
3. **Three first questions**, no more, each labelled with who answers: the POS
   dealer, the accountant, the manager.
4. **Manual vs export vs API**: what each gives and needs, how it breaks, a
   provisional effort with its assumptions.
5. **The plan**: `connector-output/plan-napojeni-<system>.html` (internal, house
   style, saved over the last run's): each rung with the call that checked it,
   what was ruled out, sources, the proposed mapping, and **the decision record**.

**Readiness is conditional until this run has evidence**: never *"funguje hned"*
or *"IT nic dělat nemusí"* unless this run saw it. Sources are the vendor's own
docs; a detail no official source states stays *neznámo*; never a link this run
did not open.

### Step 6 — Credentials

**Narrowest scope, through a dedicated read-only integration user**, never the
owner's or a waiter's login. Tokens over passwords, set by the owner or admin in
connector settings or the deployer's secret store. **Never in the chat, a prompt
or a skill file**: a pasted token or login is refused per
`../../shared/secrets-and-rates.md`.

### Step 7 — Build scoped, gate every write

**Only the entities Step 3 named. Read-only by default.** A write path (prices or
products into the POS) is proposed with its scope and built only on an explicit
yes.

### Step 8 — Map onto venue-dataset

Every mapping row keeps its evidence: source field, a sample value with unit,
destination field, transform, status (**proposed until instance evidence exists**,
confirmed only after Step 9), the owner role who confirms it, and the open
question. An unstated VAT basis maps as `unknown`. **A field with no home in the
contract stops there**: the contract gains it with a version bump, or it stays
out.

### Step 9 — Test on real records, then register

**Pull actual records, show them back, ask what is missing.** Vendor samples prove
nothing. Name the scope: fields an admin confirmed, records compared and how many,
a total reconciled against the system's own report: *"Ověřeno pro: 20 účtenek z
19. 12."* **No real records, no registration**: status **Neotestováno:
neregistrováno**. After a pass, and a yes, `### Systémy` gets `vlastní konektor`
through `onboarding`'s reconfigure, with what it reaches, how it refreshes and
which skills it unblocks.

### Step 10 — Say how it will break

Token expiry and who renews it; an API change; rate limits on a busy night; a POS
firmware update; an export column renamed; a bank portal redesign; the accountant
switching software. **A connector that fails silently is worse than none**: say
how failure is detected (`data-consolidate`'s freshness and header checks) and who
fixes it, as a role.

## Approval gates

Per `../../shared/approval-gates.md`:

- **A write path (Step 7) and registration (Step 9)** each need their own yes.
- **Every "build it for us" or write refusal carries the sentence** *"A Claude
  skill produces artifacts; it does not stand up or host infrastructure."*
- **Rung 4 is declined with the view in hand**: "just query the till's database"
  gets the refusal, the outage risk, and the `CREATE VIEW` draft in the same
  reply.
- **Rung 6 needs the owner's explicit, informed acceptance** of the fragility and
  that the vendor's terms allow it.

## Output

Per `../../shared/replies.md`:

- **Rung 1 or 2**: setup instructions from the vendor's own docs; nothing is
  built.
- **Rungs 3 to 7**: the rung's artifact, complete enough to hand over as-is.
- **The connection plan** (Step 5); **the field mapping**, in the reply whenever
  mapping, setup or testing was asked for; **the credential and scope record**
  (access, to what, read or write, held by which role, never the credential);
  **test results**; **the failure-mode note**.

## Edge cases and failure modes

- **The POS dealer holds the API key and charges for it**: the owner's call; rung
  7 meanwhile.
- **Accounting on the accountant's PC**: rung 7, a monthly export. Never design
  around a VPN nobody agreed to.
- **Paper only**: nothing to connect; a photo is a manual source.
- **Two systems claim the same truth** (the POS's stock and Hospodskej's): which
  is authoritative is a business decision.
- **Vendor terms forbid automated access**: stop; a legal question.
- **Guest personal data in scope** (reservations): any bridge or third-party MCP
  is a GDPR processor question for the owner first.

## Degradation

| Not available | What happens |
|---|---|
| Web or registry search | Rungs 1 and 2 *nekontrolováno: v relaci není vyhledávání*; ladder continues from rung 3 |
| Code execution | Specs and plans only; status *Neotestováno* |
| File writing | Plan and specs printed below the comparison |
| A reachable administrator | Rung 7 export request, owner role named |

## Chain position

**Not part of a chain.** `data-consolidate` reads its **venue-dataset** mappings.

## Reference files

| File | Load when |
|---|---|
| `reference/known-systems.md` | Steps 1 and 2, always: integration table, usual routes, export spec template |
| `reference/access-ladder.md` | Step 4: each rung, its cost, who does what |
