# Revisions: when the guest comes back

**Most of the work on an event offer is the second and third version.** A
guest who asks for a discount, a guest who adds twenty people, a guest who
swaps the tatarák for something cheaper and asks for the same price per head.
That is core behaviour, not a follow-up.

## A counter is not a new offer

Revise the existing offer in place: same offer, next version
(`nabidka-akce-2027-01-23-v2.docx`), with a change record. **A second,
unlinked offer for the same evening** is how a venue ends up with two prices
in circulation and no record of what it conceded.

## The change record

| Field | Content |
|---|---|
| Version and date | `v2`, 2026-12-22, on the same offer |
| What the guest asked | In their words, with the source (`email:zprava-7`) |
| What changed | Line by line, old value to new value, at each headcount |
| **Why it changed** | The reason, not just the delta |
| What was asked and declined | Concessions the manager did not give |

**The "why" is the column that matters.** Six months later someone needs to
know whether the price per head fell because the headcount rose (fixed costs
spread wider, repeatable), because beef got cheaper (re-checked price, dated),
or because four points of margin were given away to win the party (a
concession, not repeatable). Three different facts; only one of them is a
discount.

**Record what was declined too.** A company that asked for free welcome
drinks and did not get them will ask again next December.

## Re-derive, never patch

When something changes, **re-run the affected lines and let the total follow.**

- **Headcount changed** (the guest now says 60): G3 covered 40-50 and nothing
  else, so G3 is asked again with the new headcount, then food, drinks and
  staff steps re-compute and fixed costs re-amortise at 60. A total scaled by
  60/50 is wrong: the fourth server, the bigger room, the second dishwasher.
- **Menu changed** by the guest: G3 again for the menu, then the food line
  from the new recipe-cost records.
- **Prices re-checked** since v1: new invoice prices, dated, in the records;
  the change record says the cost moved, not the margin.
- **Price counter only**: nothing in the evening changed, so nothing is
  re-costed and **the menu is not reopened**. The margin line moves, and the
  record says so.

Then show the diff against the previous version at each headcount. A
calculation whose front page no longer reconciles with its own lines is the
document the manager was going to defend.

## Margin concessions are shown, never absorbed

A lower price with the same scope means **margin moved**: before and after,
in Kč per guest and in total, on the internal sheet. Never present it as if
a cost fell. The manager needs to see how much room is left before the next
round, and below `event_min_margin_pct` the flag returns.

## Scope creep inside a price counter

Guests bundle: *"Šlo by to za 790? A ještě bychom chtěli welcome drink a o
hodinu déle."* **Separate them.** The price request is one line in the change
record; the welcome drink and the extra hour are scope, each priced as its own
line (drinks cost, staff hours × rate), so the manager sees that 790 with the
additions is a far bigger concession than 790 alone. Then the manager decides
whether to give scope, price, or neither.

*"Host chce 790 Kč místo 890 Kč a k tomu welcome drink a hodinu navíc. Samotná
sleva je −100 Kč na osobu z marže. Welcome drink a hodina navíc stojí dalších
58 Kč na osobu nákladu. Dohromady by marže klesla pod nastavené minimum."*

## Every revision passes the gate

A revision is a guest-facing document like any other: drafted, shown with its
diff and the outbound check re-run on the new guest block, and **released by
the manager at G4**. Nothing goes out because version 1 was already approved.
The intake form's `offer_ref` moves to the released version only after G4.
