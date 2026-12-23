# Kegs, yield and pours

**Every yield and every portion comes from the venue's own setup or
measurement, never from a typical figure.** Without one, the line says
*"výtěžnost nenastavena"* and how to measure it.

## Draught beer

**A keg never yields 100 %**: foam, line flushing (sanitace), the last litre,
spills. A beer with no yield set shows a steady manko roughly the size of that
loss.

**How Hospodskej books it.** A stock item can carry a yield percentage. The
POS sync then books a yield-loss deduction beside each pour, and the zrcadlo
counts it as sold. Check whether a yield is set before reading a manko as
anything else.

**Never count the same loss twice.** If the yield includes line cleaning,
cleaning must not also be written off; if the venue writes off each cleaning,
the yield must exclude it. Ask which the venue does and record it in setup.

**Measuring the yield (setup only).** Over several kegs between two counts:
litres sold by the POS ÷ litres tapped (kegs × their stated size), with the
line cleanings in that period listed. Recorded with who measured it and when.
One keg is not a measurement.

**Counting a partial keg.** Weigh it and subtract the weight of an empty keg of
the same type. The kg to litre factor is the one the venue set, never guessed.

**Pour styles.** Šnyt and mlíko hold less beer than their glass: a button set
to the glass size deducts too much and the beer shows a přebytek. The portion is
measured, not assumed.

**Tank beer and flow meters.** Meter litres against POS litres is the best
check there is; report it first.

**Packaging is not stock.** An empty keg, crate or CO2 cylinder on the count
sheet is removed, not valued.

## Spirits

- **The portion on the POS link must match the pour**: 0,04 l for a 4 cl
  panák, 0,02 l for 2 cl. A link left at portion 1 on a litre item deducts a
  whole litre per shot: a huge přebytek.
- **Partial bottles**: counted by weight (full and empty weight per brand, from
  setup) or in tenths by eye (off by a shot or two on a 1 l bottle), and the
  method is stated.
- **Cocktails**: a spirit sold only inside one (Aperol in a Spritz) has no
  button price; Hospodskej values it through the cocktail's price, or the manual
  sale price when set.
- **Kitchen use** (flambé, sauces) is a transfer from the bar, or it is manko.

## Wine and sparkling

- **By the glass** from a 0,75 l bottle: one item in litres, each glass button
  with its own portion. Open bottles are counted by level. An oxidised bottle
  poured away is a write-off.
- **A bottle sold whole and by the glass** works on one litre item. A 0,2 l
  lahvička bought as its own piece belongs on its own item (cause 12 in
  `variance-causes.md`).

## Other bar items

- **Draught soft drinks (post-mix, Kofola na čepu)**: the mixing ratio comes
  from the supplier's specification; never guessed.
- **Coffee**: the dose per espresso in grams is in the recipe; grinder purge,
  test and training shots are real loss, recorded as write-offs with a note or
  left as an explained remainder.
