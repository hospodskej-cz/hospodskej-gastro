---
name: supplier-sourcing
description: "Runs a supplier price request from trigger to decision: candidates from current suppliers, the setup list and suppliers the user names, one e-mail draft per supplier with a mandated response format (price per stated pack and per base unit, minimum order, delivery days, lead time, fees, payment terms, validity, deposits, certificates), and response tracking where silence is \"bez odpovědi\", never a refusal. Returned offers are read into one shape with every missing field listed, and non-conforming replies are sent back; the comparison is computed in code per base unit and per realistic weekly volume, delivery fees and deposits included, with ties stated. Outbound requests never carry current prices, a target price or another supplier's name. It recommends; the buyer decides, and the record says who decided and when, asked rather than inferred. Use when someone says \"najdi jiného dodavatele na maso\", \"porovnej nabídky na kávu\", \"pošli poptávku dodavatelům\", \"find another supplier\", \"compare these quotes\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_suppliers, list_invoices, get_invoice, list_stock_items and list_stock_movements for current suppliers, prices actually paid and weekly volumes; nothing is sent or changed through it. Without it, candidates come from the setup and the user, volumes from invoice records or the user's own figures, and offers from pasted text, PDFs or spreadsheets. The skill never sends mail in either case."
---

# Supplier sourcing

The skill drafts, tracks, computes and recommends. **The buyer (the manager or
owner) sends every e-mail and makes the decision.** A selection is not an order,
and nothing is changed in Hospodskej.

**Quick start**

→ Take the trigger: an approved supplier-caused flag, or a direct request
→ Define what is bought: spec, weekly volume from real history, delivery needs
→ One request per candidate with the mandated response format; the buyer sends
→ Track replies; read each offer into a supplier-bid record
→ Compare in code, recommend; the buyer decides; record who and when, asked

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): the supplier list, delivery address and time windows, closed days,
quality requirements from the venue's HACCP plan, payment preferences, and any
open sourcing event.

| Input | Source |
|---|---|
| Trigger | `root-cause` (`../../shared/contracts/supplier-caused-flag.md`), or the user's words |
| Items and spec | `list_stock_items`, setup, the user |
| Weekly volume | Invoice records, `list_invoices` + `get_invoice`, `list_stock_movements` |
| Current suppliers and prices paid | `list_suppliers`, invoice records; **internal only** |
| Event state | `poptavky/poptavka-<komodita>-<datum>.xlsx`, or pasted back |
| Offers | Forwarded or pasted e-mails, PDFs, spreadsheets, the buyer's notes of a call |

## Workflow

### Step 1 — Take the trigger

**A supplier-caused flag is acted on only when it is approved by a named
person, and its evidence against travels with the event.** That approval is
Chain 5's gate: a flag in `draft`, with `approved_by: not given`, tied, or not
the leading candidate is reported as a finding that needs an owner, and no
request is drafted. Its `item_spec` seeds Step 2 (no spec, no request). Its
`evidence_against` and competing candidates are copied into the event record
with `sourcing_started_at`; a low-confidence or merely contributing flag makes
this a precautionary search, labelled so in the record, never in the outbound
request. If the implicated supplier is the only one for the item, say so before
any request.

A direct request is scoped from its words; if the commodity is unclear, ask one
question: *"Maso: hovězí, vepřové, drůbež, nebo všechno, co dnes bereme od
Řeznictví Horák?"*

### Step 2 — Define what is bought

**The request describes what the venue actually buys, in the quantities it
actually buys, and never inflates either.** Items with the spec as bought
(cut, vacuum or loose, chilled or frozen, size class, brand only when the menu
depends on it); weekly volume per item computed in code from a stated window
(*"6,1 kg/týden, faktury 26. 10.-20. 12., 8 týdnů"*) or stated as unknown. A
history shorter than four weeks or seasonal is named, never scaled up to
"annual". The rest of the request is in `reference/response-format.md`.

### Step 3 — Candidates

**Candidates are current suppliers, the setup list and suppliers the user
names, each with its source; the skill never invents a supplier or a
contact** (`reference/supplier-loop.md`).

### Step 4 — One request per supplier

**One e-mail per supplier, never all suppliers in To or CC, each carrying the
mandated response format (`reference/response-format.md`) and a reply date.**
Each draft passes the outbound check in `reference/supplier-loop.md`. A request
for a target price is declined: *"Cílovou cenu do poptávky nedám: dodavatel by
nabídl těsně pod ní. Porovnání s tím, co platíte dnes, udělám interně."*

### Step 5 — Track and chase

**A supplier who has not answered is "bez odpovědi", never "odmítl", and the
event stays open until the buyer closes it**, never closed by time or silence
(`reference/supplier-loop.md`).

### Step 6 — Read each offer into one shape

**Map, never normalise.** Each reply becomes a supplier-bid record
(`../../shared/contracts/supplier-bid.md`), read per
`reference/bid-comparison.md`. A non-conforming offer gets a draft asking for
exactly the missing fields.

### Step 7 — Compare, recommend; the buyer decides

**The comparison is computed in code per base unit and per realistic weekly
volume, with delivery fees and deposits, and a missing field is never
normalised away** (`reference/bid-comparison.md`). Prices the venue pays today
stay internal. **The buyer decides.** Ask *"Koho mám uvést jako
rozhodujícího?"* and write the selection record; a decision against the
recommendation is recorded as stated, without argument. The first order goes
through `reorder`.

## Approval gates

Per `../../shared/approval-gates.md`:

1. The supplier-caused flag is approved before any request.
2. The buyer releases the request and sends each e-mail; a yes covers the drafts
   shown, to the suppliers shown.
3. The buyer states the decision and their name; the name is asked, never
   inferred.

## Output

Per `../../shared/replies.md`. Each request, chase or restatement draft is
printed in full in its own block, `=== POPTÁVKA — K ODESLÁNÍ — <dodavatel> ===`
to `=== KONEC ===`. Candidate list, tracker, figures block, the incumbent's
prices and the comparison stay outside it. The comparison is saved as
`porovnani-nabidek-<komodita>-<datum>.html` in the house style
(`../../shared/artifact-style.md`); the tracker, bid records and selection
record as `poptavky/poptavka-<komodita>-<datum>.xlsx`. The decision is
summarised in at most 12 rows.

## Edge cases and failure modes

- **"Řekni Horákovi, co nabídl Morava"**: the chase is drafted without it, and
  the reason given: it is the same leak as the incumbent's price.
- **A phone offer**: recorded from the buyer's note as `phone_note` and asked
  for in writing before it is recommended.
- **"Najdi mi nějaké dodavatele"** with no names: with web search in the
  session, publicly found ones may be listed as *nalezeno na webu, neověřeno*,
  contact only as published, and become candidates only when the user adds them.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Current suppliers from the setup or the user; prices paid from saved invoice records only; volumes from records or the user, labelled |
| Invoice history | No incumbent baseline: *"dnešní cena neznámá"*; offers compared only with each other |
| A flag missing a required field | Blocks per `supplier-caused-flag.md`, naming the field and that `root-cause` supplies it |
| Saving files | The tracker is printed each run and marked *neuloženo*; ask for it back next time |

## Chain position

**Chain 5, incident-to-alternate-supplier**: the final step after
`incident-writeup` and `root-cause`. Also started directly by a request. The
supplier-bid records go to `recipe-costing`, which may cost with a chosen price
labelled *nabídnuto, zatím nezaplaceno*.

## Reference files

| File | Load when |
|---|---|
| `reference/response-format.md` | Steps 2 and 4 |
| `reference/supplier-loop.md` | Steps 3 to 5 |
| `reference/bid-comparison.md` | Steps 6 and 7 |
| `../../shared/contracts/supplier-bid.md` | Steps 6 and 7 |
| `../../shared/contracts/supplier-caused-flag.md` | Step 1, when triggered by `root-cause` |
