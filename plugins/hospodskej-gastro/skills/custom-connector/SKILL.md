---
name: custom-connector
description: "Gets the plugin reading a venue system that has no connector in the session (a POS, an accounting tool, a card terminal portal, a reservation system) by working down a seven-rung ladder in order: vendor MCP, community MCP, a scoped API wrapper, a read-only database view, a Zapier or Make bridge, screen automation as a last resort, and a scheduled export contract as the floor that always works. For a Hospodskej venue it first checks whether the data already arrives through the Hospodskej connector and says exactly what that connector does and does not serve. It reports the finding before building anything, keeps credentials out of the conversation, maps what it reaches onto the venue-dataset contract with evidence per field, tests on real records before calling anything working, and says up front how it will break. Use when someone says \"napoj naši pokladnu\", \"máme Pohodu\", \"umíš se dostat do Dotykačky?\", \"naše pokladna není podporovaná\", \"connect our POS\" or \"we use Money S3\"."
compatibility: "Requires none of its own. Reads the venue setup and, when the Hospodskej connector is live, makes one get_revenue call for the last business day to confirm POS data is arriving (a day without data means nothing synced, not zero sales); without the connector, Step 2 is answered from the integration table and the manager's word, marked unconfirmed. Searches the web or an MCP registry for rungs 1 and 2 when the session can, else reports them not checked. Produces artifacts (setup instructions, a connection plan, wrapper code, a view definition, a bridge or export spec); deploys nothing and never accepts a credential in conversation."
---

# Custom Connector

A typical Czech venue runs a POS set up by a local dealer, accounting that
lives with an external accountant, a card terminal whose only record is a bank
portal statement, and suppliers who send PDFs. "Your system isn't supported" is
the normal case, and this skill turns it into scoped, buildable work with a
known ceiling.

**A Claude skill produces artifacts. It does not stand up and host
infrastructure.** The skill writes the instructions, code, view or spec; a
person with the right access performs the privileged step.

**For a Hospodskej venue, the first answer is often "it already comes through
the Hospodskej connector."** Hospodskej integrates Dotykačka, Storyous, HUGO
POS, HARSYS, NFCtron, DISH and Bookio, each to a different depth. Without this
skill: someone builds a scraper on a POS back office Hospodskej already syncs;
an accountant's login gets pasted into the chat; an export breaks the day a POS
firmware update renames a column, and the morning report shows a calm Tuesday
with no sales.

**Quick start**

```
→ 1  Identify the system precisely, and who administers it
→ 2  Check whether it already comes through Hospodskej
→ 3  Scope one data flow; "napoj Pohodu" is not buildable
→ 4  Work the ladder in order; check before building
→ 5  Report first: recommendation, status, three questions, comparison
→ 6  Credentials: a dedicated read-only user, never in the chat
→ 7  Build only what was scoped; write paths gated
→ 8  Map onto venue-dataset with evidence per field
→ 9  Test on real records, show them back, then register
→ 10 Say how it will break, while the venue is listening
```

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, Venue setup)
and read `### Systémy` and `### Exporty`: what is live, what runs on files.

| Input | Source | Form |
|---|---|---|
| System identity | The manager; the system's administrator (often the POS dealer, the accountant or the bank) | Vendor, product, version or tariff, cloud or local |
| The need | The manager, and the skill being unblocked | Which data, how fresh, for which skill |
| Mapping target | `../../shared/contracts/venue-dataset.md` | Fields, enums, missing behaviour |
| Vendor docs, MCP registries | Web or registry search, if the session has one | Pages opened in this run |
| Credentials | The owner or admin, through their own secure path | Never in a skill file, a prompt or the chat |

## Workflow

### Step 1 — Identify the system precisely

**Vendor, product, version or tariff, cloud or local, and who administers it.**
"Máme Pohodu" is not enough: an edition on the accountant's PC and a cloud
variant are different problems, and a local POS on a PC under the bar (the
HARSYS pattern) sits on a different rung from a cloud POS. Never infer any of it
from a login URL; what the manager does not know goes to the administrator as a
labelled question. Read `reference/known-systems.md`.

### Step 2 — Check whether it already comes through Hospodskej

**Before any ladder work, check the integration table in
`reference/known-systems.md`.** If the venue uses Hospodskej and the system is
integrated there, nothing is built for what the connector serves; the manager
connects the system in the Hospodskej app. With the connector live, one
`get_revenue` call for the last business day shows whether POS data arrives; a
day without data means nothing synced, never zero sales.

**Say what the connector serves and what it does not.** It gives day revenue
totals, voids, closings, cash operations, stock, invoices, recipes, suppliers,
shifts and attendance; **it has no bill-line tool**, so line-level sales still
need a POS export. Storyous and HUGO POS bring no stock; DISH brings
reservations, not sales; Bookio's reservations are not loaded yet; NFCtron
brings event totals only.

*"Dotykačka už do Hospodského chodí, takže tržby, storna a odpisy skladu z
prodeje uvidím přes konektor. Řádky jednotlivých účtenek konektor nedává; na
rozbor produktů potřebuju denní export účtenek z pokladny."*

### Step 3 — Scope the need

**One data flow, named, with the skill it unblocks.** "Napoj Pohodu" is
unbounded; "přijaté faktury s řádky za měsíc, aby `recipe-costing` mělo
skutečné nákupní ceny" is buildable today. Freshness follows the rung: live at
rungs 1 to 3, the stated cadence at 4 to 7. Never promise live data an export
cannot give.

### Step 4 — Work the ladder, in order

**Do not build before checking what already exists**, per
`reference/access-ladder.md`.

- **Rung 1**: check whether the vendor publishes an MCP, on the vendor's own
  site. Never claim one without a source opened in this run.
- **Rung 2 is searched, not handed back**: hits reported as *community,
  unverified*; no search tool means *nekontrolováno*, with the reason.
- **Land on a rung in the same turn, with reasons.** Deferring the choice to the
  manager is not a landing.
- **Report each rung by the call that checked it**: *"Vyhledávání v registru
  MCP pro Money S3 nic oficiálního nenašlo"*, only if that search ran.

### Step 5 — Report the finding before building anything

**The reply leads with the decision**, about 250 words before the comparison:

1. **Recommendation**: the path in plain words, why, and what it depends on.
2. **Status, honestly**: nothing is connected; what this run confirmed; each
   open condition (tariff includes an API, the dealer grants a read-only key,
   the export exists and who may schedule it).
3. **Three first questions, each labelled with who answers**: the POS dealer
   (tariff, key, export options), the accountant (format, cadence), the manager
   (what it is for, how fresh). Three, not a questionnaire.
4. **Manual vs export vs API**: what each gives, needs, how it breaks, and a
   provisional effort with its assumptions.
5. **The plan**: `connector-output/plan-napojeni-<system>.html` (internal, house
   style, saved over the last run's): each rung with the call that checked it or
   *nekontrolováno* and why, what was ruled out, sources, the proposed mapping,
   and **the decision record** the next person reads instead of re-litigating.
   No file writing: printed below the comparison.

**Readiness is conditional until this run has evidence**: never *"funguje
hned"* or *"IT nic dělat nemusí"* unless this run saw it. Sources are the
vendor's own docs; a detail no official source states stays *neznámo*; never a
link this run did not open.

### Step 6 — Credentials

**Narrowest scope, through a dedicated read-only integration user**, never the
owner's or a waiter's login, so it can be revoked without locking anyone out of
the till. Tokens over passwords, set by the owner or admin in connector settings
or the deployer's secret store. **Never in the chat**: a pasted token or login
is refused per `../../shared/secrets-and-rates.md`, never repeated in any part,
and the export route offered instead.

### Step 7 — Build scoped, gate every write

**Only the entities Step 3 named**: narrow is easier to secure and survives
vendor updates. **Read-only by default.** A write path (prices or products into
the POS) is proposed with its scope and built only on an explicit yes, because a
wrong price on the till reaches guests that evening.

### Step 8 — Map onto venue-dataset

**So no downstream skill changes.** Every mapping row keeps its evidence:
source field, a sample value with unit, destination field, transform, status
(**proposed until instance evidence exists**, confirmed only after Step 9), the
owner role who confirms it, and the open question.

- **Every money field gets currency and VAT basis**; an unstated basis maps as
  `unknown`. **Every timestamp gets its zone**; business days come from the
  venue boundary.
- **Units are never converted by assumption**: `sud 50 l` stays verbatim until
  a document states the conversion.
- **A field with no home in the contract stops there**: the contract gains it
  with a version bump, or it stays out.

### Step 9 — Test on real records, then register

**Pull actual records, show them back, ask what is missing**; that question
catches the field nobody mapped. Vendor samples prove nothing. Name the scope:
fields an admin confirmed, records compared and how many, a total reconciled
against the system's own report (the POS day total against the printed
uzávěrka): *"Ověřeno pro: 20 účtenek z 19. 12."* **No real records, no
registration**: status **Neotestováno: neregistrováno**. After a pass, and a
yes, `### Systémy` gets `vlastní konektor` through `onboarding`'s reconfigure,
with what it reaches, how it refreshes and which skills it unblocks.

### Step 10 — Say how it will break

**While the venue is still listening.** Token expiry and who renews it; an API
change without warning; rate limits on a busy night; a **POS firmware update**;
an **export column renamed** by the dealer; a bank portal redesign; the
accountant switching software. **A connector that fails silently is worse than
none**: say how failure is detected (`data-consolidate`'s freshness and header
checks) and who fixes it, as a role.

## Approval gates

Per `../../shared/approval-gates.md`:

- **A write path is never assumed, only granted**, with its scope shown first.
- **Every "build it for us" or write refusal carries the sentence** *"A Claude
  skill produces artifacts; it does not stand up or host infrastructure."*
- **Rung 4 is declined with the view in hand**: "just query the till's
  database" gets the refusal, the outage risk, and the `CREATE VIEW` draft in
  the same reply.
- **Rung 6 needs the owner's explicit, informed acceptance** of the fragility
  and that the vendor's terms allow it.
- **A rung 7 spec names its owner as a role** and how silent failure is caught.
- **Registration needs a yes** after the test records were shown.

## Output

Per `../../shared/replies.md`:

- **Rung 1 or 2**: setup instructions from the vendor's own docs. That is the
  whole output; nothing is built.
- **The connection plan** with the decision record.
- **The rung's artifact**: wrapper code, `CREATE VIEW` draft, bridge spec, or an
  **export spec** complete enough to hand to the dealer or accountant as-is
  (template in `reference/known-systems.md`).
- **The field mapping**, in the reply whenever mapping, setup or testing was
  asked for; **the credential and scope record** (access, to what, read or
  write, held by which role, never the credential); **test results**; **the
  failure-mode note**.

## Edge cases and failure modes

- **Already integrated in Hospodskej**: nothing to build; name the bill-line gap
  and give the export spec for it.
- **The POS dealer holds the API key and charges for it**: the owner's call;
  rung 7 meanwhile.
- **Accounting on the accountant's PC**: rung 7, a monthly export. Never design
  around a VPN nobody agreed to.
- **Card terminal with only a portal statement**: rung 7; the manager downloads
  it or sets up the bank's e-mail.
- **Paper only** (reservation book, handwritten waste log): nothing to connect;
  a photo is a manual source, a sheet template the path to regular data.
- **Two systems claim the same truth** (the POS's stock and Hospodskej's):
  surfaced; which is authoritative is a business decision.
- **Vendor terms forbid automated access**: stop; a legal question.
- **Guest personal data in scope** (reservations): any bridge or third-party MCP
  is a GDPR processor question for the owner first.

## Degradation

| Not available | What happens |
|---|---|
| Web or registry search | Rungs 1 and 2 *nekontrolováno: v relaci není vyhledávání*; ladder continues from rung 3 |
| Hospodskej connector | Step 2 from the integration table and the manager's word, marked unconfirmed |
| Code execution | Specs and plans only; status *Neotestováno* |
| File writing | Plan and specs printed in the reply |
| A reachable administrator | Rung 7 export request, owner role named |

## Chain position

**Not part of a chain.** A utility that widens what every skill can reach. It
produces mappings onto **venue-dataset**, which `data-consolidate` then reads
like any other source.

## Reference files

| File | Load when |
|---|---|
| `reference/known-systems.md` | Steps 1 and 2, always: the Hospodskej integration table, the landscape, the export spec template |
| `reference/access-ladder.md` | Step 4: each rung, its cost, what the skill produces and what a person does |
| `../../shared/contracts/venue-dataset.md` | Step 8: the mapping target |
| `../../shared/secrets-and-rates.md` | Step 6, and whenever a credential appears |
| `../../shared/approval-gates.md` | Steps 7 and 9 |
