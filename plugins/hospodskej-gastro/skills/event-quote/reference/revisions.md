# Revisions: when the guest comes back

## A counter is not a new offer

Revise the existing offer in place: same offer, next version
(`nabidka-akce-2027-01-23-v2.docx`), with a change record. **Never a second,
unlinked offer for the same evening.**

## The change record

| Field | Content |
|---|---|
| Version and date | `v2`, 2026-12-22, on the same offer |
| What the guest asked | In their words, with the source (`email:zprava-7`) |
| What changed | Line by line, old value to new value, at each headcount |
| **Why it changed** | The headcount rose (repeatable), a price was re-checked (dated), or margin was given away (a concession, not repeatable) |
| What was asked and declined | Concessions the manager did not give |

## Re-derive, never patch

When something changes, **re-run the affected lines and let the total follow.**

- **Headcount changed** (the guest now says 60): G3 covered 40-50 and nothing
  else, so G3 is asked again, then every line re-computes at 60. A total
  scaled by 60/50 is wrong: it misses the fourth server and the bigger room.
- **Menu changed** by the guest: G3 again for the menu, then the food line
  from the new recipe-cost records.
- **Prices re-checked** since v1: new invoice prices, dated, in the records;
  the change record says the cost moved, not the margin.
- **Price counter only**: nothing is re-costed and **the menu is not
  reopened**. The margin line moves, and the record says so.

Then show the diff against the previous version at each headcount.

## Margin concessions are shown, never absorbed

A lower price with the same scope means **margin moved**: shown before and
after, in Kč per guest and in total, on the internal sheet, never as if a cost
fell. Below `event_min_margin_pct` the flag returns.

## Scope creep inside a price counter

**Separate a discount from the additions bundled with it.** Each addition is
scope, priced as its own line (drinks cost, staff hours × rate); the manager
decides whether to give scope, price, or neither.

*"Host chce 790 Kč místo 890 Kč a k tomu welcome drink a hodinu navíc. Samotná
sleva je −100 Kč na osobu z marže. Welcome drink a hodina navíc stojí dalších
58 Kč na osobu nákladu. Dohromady by marže klesla pod nastavené minimum."*

## Every revision passes the gate

The outbound check runs again on the new guest block, and **the manager
releases it at G4**. The form's `offer_ref` moves only after G4.
