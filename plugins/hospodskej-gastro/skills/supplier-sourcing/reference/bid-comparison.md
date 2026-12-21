# Reading offers, comparing them, recording the decision

Steps 6 and 7 of `supplier-sourcing`.

## Reading an offer

- **One supplier-bid record per reply**, every value with its source (file and
  page, sheet and row, or e-mail subject and date); shape in
  `../../../shared/contracts/supplier-bid.md`.
- **Map, never normalise.** A carton price stays a carton price. A kilo price
  divided out of it is stored with `derived: true`. A price with no stated VAT
  basis keeps `basis: not_stated` and is not silently treated as net.
- **Silence is missing, not "none" and not "included".** No word on deposits is
  *zálohy neuvedeny*; no word on delivery is *doprava neuvedena*.
- **`fields_missing` is computed by checking every line of the format**, not by
  noticing what stands out.
- A restated offer is a new record with `supersedes`; the old one stays.
- The reading is shown to the buyer as a short table and their confirmation
  sets `approval_state: approved` on the bid.

## The comparison, in code

All of it runs over the bid records and invoice records in code, with a
figures block (`../../../shared/computed-figures.md`). Two views:

**1. Per base unit, per item.** Price per kg, l or ks bez DPH as quoted.
Derived values in their own column, labelled. Gross-only or unstated-basis
prices are not ranked against net ones.

**2. Per realistic week.** For each supplier, at the venue's own weekly
volume per item (Step 2's figure, with its window):

```
packs_per_week   = ceil(weekly_volume / pack_size)       per item, whole packs
goods_per_week   = sum(packs_per_week * price_per_pack)
deliveries       = deliveries per week the venue needs, within the supplier's days
fee_per_week     = deliveries * delivery_fee, minus deliveries whose order value
                   reaches the free-delivery threshold
deposits_tied    = packaging per delivery * deposit per piece   (shown apart: money
                   tied up, not a cost, unless the terms say it is kept)
weekly_cost      = goods_per_week + fee_per_week
```

- **A missing field is never normalised away.** No delivery fee stated: the
  weekly cost is shown *bez dopravy (neuvedeno)* and not ranked against offers
  that state it. No pack price and no unit price: *neoceněno*, never 0.
- **The minimum order** is checked against the venue's order size per delivery;
  an order that does not reach it is flagged (the fee or the minimum applies).
- **The incumbent's column** uses the prices actually paid on recent invoice
  records, with their dates, labelled *dnešní cena z faktur*. It is internal.
- **Validity**: an offer whose validity date has passed is shown as *propadlá*
  and not recommended.
- **Non-price rows**: delivery days against the venue's need, cut-off, lead
  time, temperature and shelf-life commitments, certificates (claimed vs
  evidenced), payment terms, substitution policy. Each as stated or
  *neuvedeno*.

### Ties

**A tie is stated as a tie.** Two weekly costs closer than the venue's tie
margin from setup (or, without one, the plugin's convention of 2 % of the
lower weekly cost) are *prakticky shodné*. The recommendation then names the
non-price reason it rests on, or says there is none and the choice is the
buyer's.

*"Pražírna Letná 3 420 Kč/týden (zboží 3 120 + doprava 2 × 150), Káva
Vinohrady 3 380 Kč/týden (rozdíl 40 Kč, 1,2 %): prakticky shodné. Doporučuji
Pražírnu Letná kvůli rozvozu v úterý a pátek; Káva Vinohrady vozí jen ve
středu."*

## The recommendation

The comparison page (`porovnani-nabidek-<komodita>-<datum>.html`) leads with
the recommendation and the question for the buyer, then the per-week table,
then the per-unit table, then each offer's missing fields, then the figures
block. The recommendation gives reasons for and against, names any offer not
ranked and why, and lists suppliers *bez odpovědi*. When the trigger was a
supplier-caused flag, the flag's evidence against is restated on the page, so
the decision is made knowing the case against switching.

**The skill never decides.** With every offer missing key fields, it says
there is nothing to recommend yet and which restatements are out.

## The selection record

Written only after the buyer states the decision, with the comparison on
screen:

1. Ask the decision if it is ambiguous: switch, split, stay, or ask again.
2. Ask the name: *"Koho mám uvést jako rozhodujícího?"* Never taken from the
   account or a signature; *not given* if they decline.
3. Record `decided_at`, the compared bids, the suppliers *bez odpovědi*, the
   recommendation and whether the decision follows it.
4. **A decision against the recommendation is recorded as stated, with the
   buyer's reason in their words if they give one, and no argument.**
5. `order_placed: false`. The hand-over lists what the manager changes: in
   Hospodskej, the new supplier's card (e-mail, order days, cut-off, lead
   time) and the supplier and pack size on each moved item; the first order
   through `reorder`.

A thank-you or a "this time no" note to the other suppliers is a draft like any
other, sent by the buyer, with no prices or names of the winner.
