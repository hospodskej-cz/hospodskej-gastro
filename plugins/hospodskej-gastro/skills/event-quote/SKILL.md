---
name: event-quote
description: "Builds the offer for an event the manager decided to take, from the intake form and recipe-cost records, every number traced: food per person from recipe costs at prices actually paid, a drinks package stated as per person or consumption-based, staff hours × the loaded labour rate kept apart from food, room, extras, the venue's service charge if it uses one, and margin on its own line. Re-computes every headcount the guest gave, re-amortising fixed costs at each, with each line's VAT basis from its source. Produces two documents, the guest offer and the internal calculation, and re-reads the offer alone, rewriting it if it carries costs, margin, hours, rates or another guest's name. Revises in place when the guest counters; nothing reaches the guest until the manager releases it. Use when someone says \"připrav nabídku\", \"naceň tu akci\", \"kolik si říct za raut\", \"host chce slevu\", \"přepočítej to na 60 lidí\", \"build the event quote\", \"the guest came back on price\"."
compatibility: "Requires none. Reads the event-intake-form and recipe-cost records, and the Hospodskej connector where live: get_recipe and estimate_recipe_cost (cross-check only), list_invoices and get_stock_item (prices), get_revenue (what the evening would otherwise earn), list_shifts. The labour rate comes from labour_rate, margin and rounding from margin_rules, else the venue setup, never asked per run. Without a connector it prices from recipe-cost records and figures the manager supplies, each labelled. The offer uses the venue's own template when setup has one."
---

# Event Quote

**The cost basis is shown, always, internally**, so that the manager can
negotiate from it when the guest asks for less.

**Quick start**

```
→ G2 (take) and G3 (menu, headcount, allergens) confirmed? Else stop and say which
→ Seven lines from sources, at every headcount the guest gave. Never averaged
→ Two documents. Re-read the offer alone before showing it
→ Counter? Revise in place with a change record. G4 again, every time
```

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says: the offer template, event policy (deposit, cancellation, final
headcount deadline, service charge, room fees, dortovné, korkovné) and any
staffing rules for events.

| Input | Source |
|---|---|
| The intake form, with `g3_confirmation` | `event-inquiry-intake`, `../../shared/contracts/event-intake-form.md` |
| Cost per portion of every dish and drink on the menu | `recipe-costing`, `../../shared/contracts/recipe-cost.md` |
| Comparable events (drinks consumption, staff hours actually worked) | `data-consolidate`, the venue's past offers |
| Labour rate, margin and rounding | `labour_rate`, `margin_rules`, else setup |
| VAT rate per line | POS product setup for food and drinks; the accountant or setup for room, service charge and extras |
| Extras quotes (DJ, decor, rentals) | Supplier quotes or invoices the manager supplied |

## Workflow

### Step 1 — Load the intake form and check the gates

**Read the form's fields, never the conversation, for what was approved**, and
apply the contract's *Consumer rules*: they say what blocks (G2, G3, a
superseded form, a priced field without a source), what an override records,
and how a field stated two ways is priced. **Without G3 no price is drafted.**
"Jako minule" is not a G3 yes; the menu has to be shown and confirmed.

### Step 2 — Load the recipe costs

**One recipe-cost record per dish and drink in the G3 menu.** A record with
`firm: false` prices only with its placeholder named on the internal sheet. A
record older than the newest invoice for one of its ingredients is stale:
re-run `recipe-costing`, or price it labelled *"kalkulace z 3. 11., hovězí od
té doby zdražilo"*. A dish with no record is a blocked line, named, and the
offer is `DRŽENO` until `recipe-costing` runs; the other lines are still built.

### Step 3 — Build the lines

**Seven lines, each with its source; staff never inside food.** Read
`reference/cost-buildup.md` before the first figure.

**A required rate not set blocks the lines it feeds and every total.** With
`labour_rate` unset and nothing confirmed in setup, the staff line
shows hours only, and **no per-person price or total appears, by any route**:
not from last year's offer, not "zhruba". Everything else is still built, and
the reply names the rate that unblocks it. A labelled placeholder rate prices
the internal sheet; the offer stays `DRŽENO` until the manager accepts the
placeholder at G4 or the rate is set.

### Step 4 — Every headcount, re-computed

**Compute at each headcount the guest gave: both ends of a range and any
figure they named, never the midpoint.** Fixed costs (room, decor, cleaning,
prep and setup hours, the minimum crew) re-amortise at each.

*"Při 40 hostech 424,30 Kč bez DPH na osobu před personálem a marží, při 50
hostech 395,07 Kč: sál, výzdoba a úklid se rozpočítají na víc lidí. Třetí
číšník přibude od 46 hostů, takže personál na hosta klesá jen z 1,09 na
1,02 hodiny."*

### Step 5 — Margin on its own line

**Margin is a line, never folded into food or staff**, applied per
`margin_rules` and stated how (on the net price or on cost). A price below
`event_min_margin_pct` is flagged with the gap per guest, never silently
raised and never refused.

### Step 6 — VAT per line, from the source

**Every line's VAT rate comes from where that item is defined** (Inputs),
never from memory. A line whose source states no rate shows its net price and
*"sazba DPH neuvedena"*, and the gross total is blocked. A company offer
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

**Then re-read the guest block alone and reject it** by the list in
`../../shared/replies.md`, or if it holds a comparable, a percentage on cost,
or words like "marže", "náklady", "nákupní cena". Rewrite, then re-check.
Staff may appear as scope ("obsluha po celou dobu akce"), never as hours.
**Allergens appear only as G3 confirmed them**; a dish whose record has
`allergens_complete: false` says "alergeny ověříme", never a list that looks
complete.

### Step 8 — When the guest counters

**Revise in place with a change record; re-derive, never patch the total.**
Read `reference/revisions.md`.

## Approval gates

Per `../../shared/approval-gates.md`: **G4, nothing reaches the guest until
the manager releases it.** Every revision passes G4 again. On release, ask
*"Koho mám uvést jako schvalovatele?"* and set the form's `offer_ref`. A
headcount change after G3 re-opens G3 before any re-price.

## Output

Per `../../shared/replies.md`: both blocks printed in full, then saved as
`nabidka-akce-<event date>-v<N>.docx` (the venue's template, else a neutral
structure with the missing template named) and
`kalkulace-akce-<event date>-v<N>.xlsx`. The reply leads with the price per
person at each headcount, what is blocked, and `DRŽENO` with its reason when
the offer cannot go yet.

## Edge cases and failure modes

- **Budget below cost**: say so with the gap per person, internally; offer
  the manager a smaller menu or a consumption-based drinks line as variants.
- **Children**: their own group and price, from the venue's policy or the
  manager, never a guessed percentage.
- **Deposit and cancellation terms not in setup**: a bracketed line for the
  manager to fill; never invented terms.
- **A supplier quote for an extra is older than its validity**: labelled.
- **The guest asks for the price breakdown**: give prices per item and per
  person; costs and margin stay internal.

## Degradation

| Not available | What happens |
|---|---|
| Comparables | Drinks consumption must come from the manager, labelled, or the drinks line goes consumption-based |
| Hospodskej connector | Prices from records and files; nothing else changes |

## Chain position

**Chain 1, `event-inquiry-to-quote`**, the final step after G3. Consumes the
**event-intake-form** and **recipe-cost** records.

## Reference files

- `reference/cost-buildup.md`: Steps 3 to 6, always, before any figure
- `reference/revisions.md`: Step 8, and any change after an offer was shown
- `../../shared/secrets-and-rates.md`: Step 3, rate resolution and where rates
  may appear
