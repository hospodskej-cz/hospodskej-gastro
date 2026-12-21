---
name: event-quote
description: "Builds the offer for an event the manager decided to take, from the intake form and recipe-cost records, every number traced: food per person from recipe costs at prices actually paid, a drinks package stated as per person or consumption-based, staff hours × the loaded labour rate kept apart from food, room, extras, the venue's service charge if it uses one, and margin on its own line. Re-computes every headcount the guest gave, re-amortising fixed costs at each, with each line's VAT basis from its source. Produces two documents, the guest offer and the internal calculation, and re-reads the offer alone, rewriting it if it carries costs, margin, hours, rates or another guest's name. Revises in place when the guest counters; nothing reaches the guest until the manager releases it. Use when someone says \"připrav nabídku\", \"naceň tu akci\", \"kolik si říct za raut\", \"host chce slevu\", \"přepočítej to na 60 lidí\", \"build the event quote\", \"the guest came back on price\"."
compatibility: "Requires none. Reads the event-intake-form and recipe-cost records, and the Hospodskej connector where live: get_recipe and estimate_recipe_cost (cross-check only), list_invoices and get_stock_item (prices), get_revenue (what the evening would otherwise earn), list_shifts. The labour rate comes from GASTRO_LABOUR_RATE, margin and rounding from GASTRO_MARGIN_RULES, else the venue setup, never asked per run. Without a connector it prices from recipe-cost records and figures the manager supplies, each labelled. The offer uses the venue's own template when setup has one."
---

# Event Quote

An event offer is the venue promising a price for an evening it has not
cooked yet. **The cost basis is shown, always, internally.** "Raut 890 Kč na
osobu" is a number nobody can defend when the guest asks for 790. "890 Kč, of
which 173 Kč is food at the prices we paid Masna Novák on 11. 12., 105 Kč
drinks at the consumption of the November party, 1,1 hodiny personálu na hosta,
and the salonek, decor and cleaning spread over 40 guests" is a number the
manager can negotiate from without giving away the evening.

What goes wrong without it: food priced from the menu's selling prices instead
of what the ingredients cost; staff forgotten or folded into "food" so nobody
sees that the third server appears at 46 guests; a 40-50 headcount priced at
45; a discount that silently eats the margin; and an offer email that still
carries the internal line "marže 28 %" because it was copied from the
calculation.

**Quick start**

```
→ Load the intake form. Take confirmed (G2) and menu, headcount, allergens confirmed (G3)? Else stop and say which
→ Load a recipe-cost record for every dish. Missing or stale: name it, block that line
→ Build seven lines: food, drinks, staff, room, extras, service charge, margin
→ Staff = hours × GASTRO_LABOUR_RATE, never inside food. Rate unset: staff blocked, no total
→ Every headcount the guest gave, re-computed. Fixed costs re-amortised at each. Never averaged
→ VAT per line from its source. Never from memory
→ Two documents. Re-read the offer alone; costs, margin, hours, rates, other names: rewrite
→ Counter? Revise in place with a change record. G4 again, every time
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: the offer template, event policy (deposit, cancellation, final
headcount deadline, service charge, room fees, dortovné, korkovné) and any
staffing rules for events.

| Input | Source | Form |
|---|---|---|
| The intake form, with `g3_confirmation` | `event-inquiry-intake`, Chain 1 | `../../shared/contracts/event-intake-form.md` |
| Cost per portion of every dish and drink on the menu | `recipe-costing` | `../../shared/contracts/recipe-cost.md` |
| Comparable events (drinks consumption, staff hours actually worked) | `data-consolidate`, the venue's past offers | venue-dataset, files |
| Labour rate | `GASTRO_LABOUR_RATE`, else confirmed in setup, else labelled placeholder | Env, config |
| Margin and rounding | `GASTRO_MARGIN_RULES` (`event_min_margin_pct`, `rounding`), else setup | Env, config |
| VAT rate per line | POS product setup for food and drinks; the accountant for room, service charge and extras | POS export or connector, setup |
| Extras quotes (DJ, decor, rentals) | Supplier quotes or invoices the manager supplied | Files |
| Prior versions of this offer | `nabidka-akce-<date>-v<N>.docx` and its calculation | Files |

## Workflow

### Step 1 — Load the intake form and check the gates

**Read the form's fields, never the conversation, for what was approved.**

- `decision: take` with `approval_state: approved` is G2. Without it, quote
  only if the manager says so in this run, and the internal sheet records
  that it proceeded on an unconfirmed recommendation.
- `g3_confirmation.state: confirmed` is G3: the menu, the headcounts and the
  allergen handling. **Without it no price is drafted.** "Jako minule" is not
  a G3 yes; the menu has to be shown and confirmed.
- `inquiry_state: superseded` blocks: quote the newer form. `stale` never
  blocks and never means declined.
- A priced field with no `field_sources` entry is blocked and named.
- A `stated_two_ways` entry on a priced field (headcount, time, drinks) is
  priced at each value found, side by side, never at one silently.

### Step 2 — Load the recipe costs

**One recipe-cost record per dish and drink in the G3 menu.** A record with
`firm: false` (a placeholder price) prices only with the placeholder named on
the internal sheet. A record older than the newest invoice for one of its
ingredients is stale: re-run `recipe-costing` for it, or price it labelled
*"kalkulace z 3. 11., hovězí od té doby zdražilo"*. A dish with no record is a
blocked line, named; the other lines are still built.

### Step 3 — Build the lines

**Seven lines, each with its source; staff never inside food.** Read
`reference/cost-buildup.md` before the first figure.

1. **Food per person** from recipe-cost records × portions per person from
   G3, per guest group (the two vegans have their own plate and cost).
2. **Drinks**, stated as a per-person package (cost from recipe costs ×
   consumption from a comparable event or the manager, labelled) or
   consumption-based (the guest pays what is drunk at menu prices; the offer
   states it and shows no total).
3. **Staff hours × `GASTRO_LABOUR_RATE`**, by role, including prep, setup and
   teardown, with the step where an extra person is needed.
4. **Room / rental** by the venue's policy, or a minimum spend.
5. **Extras**: decor, music, cleaning, rentals, dortovné, each from a quote.
6. **Service charge**, only if the venue's setup says it uses one.
7. **Margin**, on its own line.

**A required rate not set blocks the lines it feeds and every total.** With
`GASTRO_LABOUR_RATE` unset and nothing confirmed in setup, the staff line
shows hours only, and **no per-person price or total appears, by any route**:
not from last year's offer, not "zhruba". Everything else is still built, and
the reply names the rate that unblocks it. A labelled placeholder rate prices
the internal sheet; the offer stays `DRŽENO` until the manager accepts the
placeholder at G4 or the rate is set.

### Step 4 — Every headcount, re-computed

**Compute at each headcount the guest gave: both ends of a range and any
figure they named.** Fixed costs (room, decor, cleaning, prep and setup hours,
the minimum crew) re-amortise at each; staff steps up where the venue's
staffing rule says. Never a price at the midpoint.

*"Při 40 hostech 424,30 Kč bez DPH na osobu před personálem a marží, při 50
hostech 395,07 Kč: sál, výzdoba a úklid se rozpočítají na víc lidí. Třetí
číšník přibude od 46 hostů, takže personál na hosta klesá jen z 1,09 na
1,02 hodiny."*

### Step 5 — Margin on its own line

**Margin is a line, never folded into food or staff**, applied per
`GASTRO_MARGIN_RULES` and stated how (on the net price or on cost). A price
below `event_min_margin_pct` is flagged, not refused: the manager may take a
thin January event on purpose. If a comparable shows what the evening would
otherwise earn (`get_revenue`, same weekday), the internal sheet sets the
event's contribution beside it.

### Step 6 — VAT per line, from the source

**Every line's VAT rate comes from where that item is defined**: food and
drinks from the POS product setup, room, extras and service charge from the
accountant or setup. A line whose source states no rate shows its net price
and *"sazba DPH neuvedena"*, and the gross total is blocked. A company offer
usually shows bez DPH plus DPH; a private guest's shows s DPH. Both say which.

### Step 7 — Two documents, then the outbound check

```
=== NABÍDKA PRO HOSTA — K ODESLÁNÍ ===
...menu per guest group, allergen information as confirmed at G3, prices at
each headcount, what is included, deposit, cancellation, final headcount
deadline, validity, assumptions...
=== KONEC ===

=== INTERNÍ KALKULACE — NEPOSÍLAT ===
...every line with its source, recipe-cost refs, hours by role, the staff
cost with the rate's source named, comparables, margin, figures block...
=== KONEC ===
```

**Then re-read the guest block alone and reject it** if it contains food cost
or margin in any form ("marže", "náklady", "nákupní cena", a percentage on
cost), purchase prices, staff hours or a rate, a supplier's or another guest's
name, a comparable, or anything from the internal block. Rewrite, then
re-check (`../../shared/replies.md`). Staff may appear as scope ("obsluha po
celou dobu akce"), never as hours. **Allergens appear only as G3 confirmed
them**; a dish whose record has `allergens_complete: false` says "alergeny
ověříme", never a list that looks complete.

### Step 8 — When the guest counters

**Revise in place with a change record; re-derive, never patch the total.** A
price drop with no change in scope is margin moving, and the record says so.
Read `reference/revisions.md`.

## Approval gates

Per `../../shared/approval-gates.md`: **G4, nothing reaches the guest until
the manager releases it.** Every revision passes G4 again; version 2 is not
pre-approved because version 1 was. On release, ask *"Koho mám uvést jako
schvalovatele?"* and set the form's `offer_ref`. A headcount change after G3
re-opens G3 before any re-price. No email is sent and no booking is made.

## Output

Per `../../shared/replies.md`: both blocks printed in full, then saved as
`nabidka-akce-<event date>-v<N>.docx` (the venue's template, else a neutral
structure with the missing template named) and
`kalkulace-akce-<event date>-v<N>.xlsx` with the figures block. The reply
leads with the headline per person at each headcount, what is blocked, and
`DRŽENO` with its reason when the offer cannot go yet.

## Edge cases and failure modes

- **Budget below cost**: say so with the gap per person, internally; offer
  the manager a smaller menu or a consumption-based drinks line as variants.
- **Children**: their own group and price, from the venue's policy or the
  manager, never a guessed percentage.
- **Deposit and cancellation terms not in setup**: the offer carries a
  bracketed line for the manager to fill; never invented terms.
- **A supplier quote for an extra is older than its validity**: labelled.
- **The guest asks for the price breakdown**: give prices per item and per
  person; costs and margin stay internal.
- **Asked to send it**: *"Odeslání je krok, který uděláte vy."*

## Degradation

| Not available | What happens |
|---|---|
| Recipe-cost records | Food line blocked per dish; offer `DRŽENO` until `recipe-costing` runs |
| `GASTRO_LABOUR_RATE` and setup rate | Staff in hours only; no total, no per-person price |
| Comparables | Drinks per-person consumption must come from the manager, labelled, or the drinks line goes consumption-based |
| VAT source | Net prices only; gross blocked, said so |
| Offer template | Neutral structure; the missing template named |
| Hospodskej connector | Prices from records and files; nothing else changes |

## Chain position

**Chain 1, `event-inquiry-to-quote`**, the final step after G3. Consumes the
**event-intake-form** and **recipe-cost** records; writes `offer_ref` back to
the form after G4.

## Reference files

| File | Load when |
|---|---|
| `reference/cost-buildup.md` | Steps 3 to 6: always, before any figure |
| `reference/revisions.md` | Step 8, and any change after an offer was shown |
| `../../shared/contracts/event-intake-form.md` | Step 1: the gate fields |
| `../../shared/contracts/recipe-cost.md` | Step 2: `firm`, `allergens_complete`, staleness |
| `../../shared/secrets-and-rates.md` | Step 3: rate resolution and where rates may appear |
| `../../shared/computed-figures.md` | Steps 3 to 6: the figures block |
