# Evidence sources, and how to read each

A cook standing at a dead combi oven at 18:30 has all of these within reach
and time to assemble none of them. Listed in order of value, which is not
the order anyone reaches for them.

## 1. The technician's own words

Whatever the technician said or wrote last time, **verbatim**: *"těsnění
dveří už je na hraně, příště měnit"*, *"vodní kámen v bojleru, chce to
změkčovač"*, *"zase ucpaný odtok"*. It is the most honest record a venue has,
written by the person whose hands were inside the machine, and nobody reads
it twice.

Read the throwaway words: **"zase", "pořád", "provizorně", "příště měnit",
"doporučuji"** each say the fault is not finished. Quote them; do not
paraphrase them into "servis proveden".

## 2. The error code and the manual

The code **exactly as displayed** (a photo of the panel is better than a
memory of it), matched to the manufacturer's troubleshooting table, **with
the page cited**: *"manuál s. 41: chyba 03 = nedostatečný přítok vody"*. A
manufacturer's statement beats an inference.

No manual to hand: report the code verbatim and unexplained, and say so. A
code is never translated from general knowledge of "what that code usually
means": codes differ between makes, models and software versions. The venue
may keep the manual in the Hospodskej wiki (`search_wiki` with the make or
"manuál").

## 3. Service history: this unit, then the same model

Where it lives in a venue: the service book (servisní sešit), technician
reports, **service-firm invoices** (`list_invoices` for the service firm,
then `get_invoice`: lines such as *"výměna napouštěcího ventilu"* are history
even when nothing else was written down), wiki service articles, and past
outage records (`report-output/records/outage/`).

- **Search this unit first, then the same model**: a sister machine in the
  other venue, or the same model's known faults from the manual or the
  technician.
- **Weight symptom similarity, then recency.** A part replaced last week is
  both a candidate cause (fitted wrong) and evidence (a recent failure).
- **Run the searches as queries and keep what they returned**: which
  entries, which dates. A count or an absence goes into the figures block
  with the search behind it (`../../../shared/computed-figures.md`).

### "Opraveno." is useless as history

*"Opraveno"*, *"OK"*, *"servis"*, *"vyčištěno"* tell nothing about what was
wrong. The same phrase on every visit is boilerplate, not ten observations.
Report coverage honestly:

> *"Myčka má 7 záznamů za 2 roky. Tři říkají, co se dělalo (ventil 3. 9.,
> odtok 12. 4., čerpadlo 2. 1.); čtyři jen „opraveno". Závěry níže stojí na
> těch třech."*

Never over-read a terse note into a pattern.

### No history is unreported, not reliable

A machine with no entries has not been recorded, which is different from a
machine that never failed (`../../../shared/absent-is-not-zero.md`). Say so:
*"Pro kávovar nemám žádné záznamy; to neznamená, že se nikdy nekazil."*

## 4. Photos

Read them for what is visible: water where it should not be, limescale,
scorch marks, a cracked seal, a part number, the display. **Describe; never
diagnose from an unclear photo.**

> *"Na fotce je voda pod levou stranou myčky a bílé usazeniny kolem
> přívodní hadice. Nepoznám, jestli voda teče z hadice nebo z odtoku, a to
> mění diagnózu. Můžete vyfotit spoj hadice zblízka?"*

## 5. Readings

For cold equipment: probe in a product's core versus the unit's display (air)
versus a logger. Each with time and where measured. A display reading taken
during a defrost is high and normal; the core of a pack moves slowly. For a
beer system: cooler temperature, CO2 pressure on the regulator as set and as
read. For a coffee machine: boiler pressure gauge, brew temperature if shown.

## 6. What staff noticed

*"Od rána to divně hučelo"*, *"včera to taky jednou vypadlo"*, *"po
odvápnění to teče víc"*. A spoken account of recent events is real evidence,
recorded as stated and labelled as such.

## The citation rule

Every ranked cause carries the specific evidence behind it: the service-book
entry with its date, the invoice line, the manual page, the photo. **A cause
with no citation is labelled *"odhad"***: an experienced guess is worth
stating, but the cook must know which causes rest on records and which on
reasoning.
