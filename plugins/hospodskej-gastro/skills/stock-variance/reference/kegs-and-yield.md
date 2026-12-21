# Kegs, yield and pours

Draught beer, spirits and wine produce most bar variance, and most of it is
measurable loss or a wrong portion, not missing stock. **Every yield and
every portion comes from the venue's own setup or measurement, never from a
typical figure.** Without one, the line says *"výtěžnost nenastavena"* and how
to measure it.

## Draught beer

**A keg never yields 100 %.** Foam on each pour, beer pushed out of the lines
when they are flushed (sanitace), the last litre and the foam when a new keg
is tapped, spills. A beer with no yield set shows a steady manko roughly the
size of that loss, every count.

**How Hospodskej books it.** A stock item can carry a yield percentage. The
POS sync then books a yield-loss deduction beside each pour (at 98 %, a litre
per 50 l keg), the zrcadlo counts it as sold, and the yield-loss report prices
it at cost. When the variance is read from a Hospodskej export, check whether
the item has a yield set before reading its manko as anything else.

**Never count the same loss twice.** If the yield percentage includes line
cleaning, cleaning must not also be written off; if the venue writes off each
cleaning (a write-off noted "sanitace"), the yield must exclude it. Ask which
the venue does and record it in setup.

**Measuring the yield (setup only).** Over several kegs between two counts:
litres sold by the POS ÷ litres tapped (kegs × their stated size), with the
line cleanings in that period listed. Recorded with who measured it and when.
One keg is not a measurement.

**Counting a partial keg.** Weigh it and subtract the weight of an empty keg
of the same type; a "half keg" by feel is a count error in waiting. The kg to
litre factor is the one the venue set; it is never guessed.

**Pour styles.** 0,3 l and 0,5 l are sold at their own buttons, and the
button's portion is what the sale deducts. Šnyt and mlíko hold less beer than
their glass: a button whose portion is the glass size, not the beer actually
poured, deducts too much and the beer shows a přebytek. The portion is
measured, not assumed.

**Valuing a beer sold in two sizes.** The sale price per litre is what the till
actually took per litre in the window (Hospodskej's realised price), so a beer
sold mostly as 0,3 l is not valued at the 0,5 l price.

**Tank beer and flow meters.** Where the tank or the tap has a meter, meter
litres against POS litres is the best check there is; report it first.

**Packaging is not stock.** Empty kegs, crates and CO2 cylinders carry deposits
(zálohy na obaly), not stock value; an empty keg on the count sheet is removed,
not valued.

## Spirits

- **The portion on the POS link must match the pour**: 0,04 l for a 4 cl
  panák, 0,02 l for 2 cl, whatever the venue serves. A link left at portion 1
  on a litre item deducts a whole litre per shot: a huge přebytek.
- **Partial bottles**: counted by weight (full and empty weight per brand,
  from setup) or in tenths by eye, and the method is stated; tenths by eye on
  a 1 l bottle can be off by a whole shot or two either way.
- **Free pouring** against a jigger is cause 9 in `variance-causes.md`:
  proportional to sales, steady across shifts. A jigger for one service is
  the check.
- **Cocktails** deduct each spirit through their recipe. A spirit sold only
  inside a cocktail (Aperol in a Spritz) has no button price; Hospodskej
  values it through the cocktail's price, or the manager's manual sale price
  when set. A cocktail with no recipe deducts nothing (cause 1).
- **Kitchen use** (flambé, sauces) is a transfer from the bar, or it is manko.

## Wine and sparkling

- **By the glass** (0,1 / 0,15 / 0,2 l) from a 0,75 l bottle: one item in
  litres, each glass button with its own portion. Open bottles at count are
  counted by level. A bottle poured away because it oxidised is a write-off.
- **A bottle sold whole and by the glass** works on one litre item. A 0,2 l
  lahvička bought and stored as its own piece does not: it belongs on its own
  item (cause 12, two packagings).

## Other bar items

- **Draught soft drinks (post-mix, Kofola na čepu)**: syrup bag-in-box with a
  mixing ratio from the supplier's specification; never guessed.
- **Coffee**: the dose per espresso in grams is in the recipe; grinder purge,
  test shots after adjusting the grind and barista training shots are real
  loss, recorded as write-offs with a note or left as an explained remainder.
