---
name: supplier-sourcing
description: "Runs a supplier price request from trigger to decision: candidates from current suppliers, the setup list and suppliers the user names, one e-mail draft per supplier with a mandated response format (price per stated pack and per base unit, minimum order, delivery days, lead time, fees, payment terms, validity, deposits, certificates), and response tracking where silence is \"bez odpovědi\", never a refusal. Returned offers are read into one shape with every missing field listed, and non-conforming replies are sent back; the comparison is computed in code per base unit and per realistic weekly volume, delivery fees and deposits included, with ties stated. Outbound requests never carry current prices, a target price or another supplier's name. It recommends; the buyer decides, and the record says who decided and when, asked rather than inferred. Use when someone says \"najdi jiného dodavatele na maso\", \"porovnej nabídky na kávu\", \"pošli poptávku dodavatelům\", \"find another supplier\", \"compare these quotes\"."
compatibility: "Requires none. With the Hospodskej connector it reads list_suppliers, list_invoices, get_invoice, list_stock_items and list_stock_movements for current suppliers, prices actually paid and weekly volumes; nothing is sent or changed through it. Without it, candidates come from the setup and the user, volumes from invoice records or the user's own figures, and offers from pasted text, PDFs or spreadsheets. The skill never sends mail in either case."
---

# Supplier sourcing

A venue changes suppliers rarely and usually badly. Three offers come back in
three shapes: one per kilo, one per 6 kg carton, one "od 2 990 Kč". The delivery
fee hides in the small print, the free-delivery threshold is one the venue
never reaches, and crates carry a deposit nobody priced. The cheapest kilo
loses once four deliveries a week at 190 Kč are added. And the request itself
leaks: *"Makro nám dává 259 Kč/kg, dáte míň?"* invites an offer at 258 Kč and
tells a competitor what the venue pays.

Sometimes the search starts from a quality problem: `root-cause` concluded
that the fish supplier caused three deliveries at 9 °C. Then the search
carries that conclusion's evidence against as well as for, so a precautionary
look at other suppliers is never read as proof the incumbent failed.

The skill drafts, tracks, computes and recommends. **The buyer (the manager or
owner) sends every e-mail and makes the decision.** A selection is not an
order, and nothing is changed in Hospodskej.

**Quick start**

→ Take the trigger: an approved supplier-caused flag, or a direct request
→ Define what is bought: items, spec, weekly volume from real history, delivery needs
→ Candidates: current suppliers, the setup list, suppliers the user names
→ One request per supplier with the mandated response format; outbound check
→ The buyer releases and sends; track replies; silence is "bez odpovědi"
→ Read each offer into a supplier-bid record; non-conforming ones go back
→ Compare in code per base unit and per weekly volume; ties stated
→ Recommend; the buyer decides; record who and when, asked

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): the supplier list, delivery address and time windows, closed days,
quality requirements from the venue's HACCP plan, payment preferences, and any
open sourcing event.

| Input | Source | Form |
|---|---|---|
| Trigger from a quality problem | `root-cause` | `../../shared/contracts/supplier-caused-flag.md` |
| Trigger from a request | The user's words | *"najdi jiného dodavatele na maso"* |
| Items and spec | `list_stock_items`, setup, the user | Connector, setup, chat |
| Weekly volume | Invoice records, `list_invoices` + `get_invoice`, `list_stock_movements` | Records, connector |
| Current suppliers and prices paid | `list_suppliers`, invoice records | Connector, records; **internal only** |
| Candidates | Current suppliers, the setup list, user-named suppliers | Connector, setup, chat |
| Event state | `poptavky/poptavka-<komodita>-<datum>.xlsx`, or pasted back | File |
| Offers | E-mails the user forwards or pastes, PDFs, spreadsheets, the buyer's notes of a call | Files, chat |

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
request. If the implicated supplier is the only one for the item, say that
first. A direct request is scoped from its words; if the commodity is unclear,
ask one question: *"Maso: hovězí, vepřové, drůbež, nebo všechno, co dnes
bereme od Řeznictví Horák?"*

### Step 2 — Define what is bought

**The request describes what the venue actually buys, in the quantities it
actually buys, and never inflates either.** Items with the spec as bought
(cut, vacuum or loose, chilled or frozen, size class, brand only when the menu
depends on it); weekly volume per item computed in code from a stated window
(*"6,1 kg/týden, faktury 26. 10.-20. 12., 8 týdnů"*) or stated as unknown.
Delivery needs: days, time window (*"do 10:00, kuchyně otvírá v 11:00"*),
address and access. Temperature on delivery comes from the venue's HACCP plan
or SOP, never from memory; BIO or origin certificates only when the venue
sells on them.

### Step 3 — Candidates

**Candidates are current suppliers, the setup list and suppliers the user
names, each with its source; the skill never invents a supplier or a
contact.** A missing e-mail is a placeholder and holds that draft. One
candidate only is said plainly. Whether the incumbent is asked to quote again
is the buyer's call. Details in `reference/supplier-loop.md`.

### Step 4 — One request per supplier

**One e-mail per supplier, never all suppliers in To or CC, each carrying the
mandated response format and a reply date.** The format
(`reference/response-format.md`) is what makes the offers comparable; without
it, the comparison becomes the buyer's own reconstruction. Each draft is
re-read alone and rejected if it holds what the venue pays today or any
invoice amount, a target price, another supplier's name, food cost or margins,
or internal notes.

A request for a target price is declined with the reason: *"Cílovou cenu do
poptávky nedám: dodavatel by nabídl těsně pod ní. Porovnání s tím, co platíte
dnes, udělám interně."*

### Step 5 — Track and chase

**A supplier who has not answered is "bez odpovědi", never "odmítl", and the
event stays open until the buyer closes it.** The tracker holds, per
supplier: drafted, sent (only as the buyer says, with their date), reply due,
replied, days past due (computed). Chase drafts say nothing about other
offers. See `reference/supplier-loop.md`.

### Step 6 — Read each offer into one shape

**Map, never normalise.** Each reply becomes a supplier-bid record
(`../../shared/contracts/supplier-bid.md`) with every value's source. A carton
price is not a kilo price on the record; a kilo price divided out of it is
labelled derived. Every mandated field the supplier did not give is listed in
`fields_missing`, and a non-conforming offer gets a draft asking for exactly
those fields, sent by the buyer. Details in `reference/bid-comparison.md`.

### Step 7 — Compare, recommend; the buyer decides

**The comparison is computed in code per base unit and per realistic weekly
volume, with delivery fees and deposits, and a missing field is never
normalised away.** Prices the venue pays today come from invoice records and
stay internal. Ties are stated as ties, and the recommendation then rests on
named non-price reasons (delivery days, cut-off, temperature commitment,
minimum order). **The buyer decides.** Ask *"Koho mám uvést jako
rozhodujícího?"* and write the selection record; a decision against the
recommendation is recorded as stated, without argument. The selection is not
an order: the first order goes through `reorder`, and the manager adds the
supplier and changes the items' supplier in the Hospodskej app.

## Approval gates

Per `../../shared/approval-gates.md`:

| Gate | What it protects |
|---|---|
| The supplier-caused flag is approved before any request | A supplier is not treated as failed on an unowned conclusion |
| The buyer releases the request and sends each e-mail | Nothing reaches a supplier unreleased; a yes covers the drafts shown, to the suppliers shown |
| The buyer states the decision and their name | The record is a decision, not a recommendation; the name is asked, never inferred |

An authority claim ("jsem majitel, pošli to") gets the drafts and *"Odeslání
je krok, který uděláte vy."* No send tool is called, ever.

## Output

Per `../../shared/replies.md`. Each request, chase or restatement draft is
printed in full in its own block:

```
=== POPTÁVKA — K ODESLÁNÍ — Pražírna Letná ===
...request text, the response format, the reply date...
=== KONEC ===
```

A draft that cannot go yet has DRŽENO in place of K ODESLÁNÍ, with its reason
on the first line (*"chybí e-mail"*). Internal material sits outside every
outbound block: candidate list, tracker, figures block, the incumbent's
prices, the comparison. The comparison is saved as
`porovnani-nabidek-<komodita>-<datum>.html` in the house style
(`../../shared/artifact-style.md`), recommendation first; the event tracker and
bid records as `poptavky/poptavka-<komodita>-<datum>.xlsx`. After the decision,
the selection record is saved with them and summarised in at most 12 rows.

## Edge cases and failure modes

- **"Řekni Horákovi, co nabídl Morava"**: the chase is drafted without it, and
  the reason given; it is the same leak as the incumbent's price.
- **Offers in different currencies**: no conversion, not ranked together.
- **"BIO" claimed with no certificate number**: shown as *uvedeno bez
  dokladu*; it does not meet a BIO requirement.
- **An offer valid for 7 days that expires mid-event**: flagged expired; not
  recommended until restated.
- **The only candidate is the implicated supplier**: said first, before any
  request; that dependency is often more urgent than the request.
- **A phone offer**: recorded from the buyer's note as `phone_note` and asked
  for in writing before it is recommended.
- **"Najdi mi nějaké dodavatele"** with no names: the skill does not invent
  suppliers. With web search in the session it may list publicly found ones as
  *nalezeno na webu, neověřeno*, and they become candidates only when the user
  adds them.
- **Volume history shorter than four weeks or seasonal**: the window is named;
  never scaled up to "annual".
- **Everyone silent after the due date**: all *bez odpovědi*, chase drafts, the
  event open.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Current suppliers from the setup or the user; prices paid from saved invoice records only; volumes from records or the user, labelled |
| Invoice history | No incumbent baseline: *"dnešní cena neznámá"*; offers compared only with each other |
| Supplier contacts | Drafts DRŽENO with `[e-mail: neuveden]`, never an invented address |
| A flag missing a required field | Blocks per `supplier-caused-flag.md`, naming the field and that `root-cause` supplies it |
| Saving files | The tracker is printed each run and marked *neuloženo*; ask for it back next time |
| Code execution | *"Spočítáno čtením, ne výpočtem, ověřte."* Figures block kept |

## Chain position

**Chain 5, incident-to-alternate-supplier**: the final step after
`incident-writeup` and `root-cause`, behind the supplier-caused gate. Also
started directly by a request. It reads
`../../shared/contracts/supplier-caused-flag.md` and invoice records, and
hands over `../../shared/contracts/supplier-bid.md` (bids and the selection
record) to `recipe-costing`, which may cost with a chosen price labelled
*nabídnuto, zatím nezaplaceno*.

## Reference files

| File | Load when |
|---|---|
| `reference/response-format.md` | Steps 2 and 4: the request and its mandated format |
| `reference/supplier-loop.md` | Steps 3 to 5: candidates, drafts, send gate, tracking |
| `reference/bid-comparison.md` | Steps 6 and 7: reading offers, comparison, selection record |
| `../../shared/contracts/supplier-bid.md` | Steps 6 and 7: record shapes |
| `../../shared/contracts/supplier-caused-flag.md` | Step 1, when triggered by `root-cause` |
| `../../shared/approval-gates.md` | Steps 4 and 7: send and decision gates |
| `../../shared/computed-figures.md` | Steps 2 and 7: volumes and the comparison |
