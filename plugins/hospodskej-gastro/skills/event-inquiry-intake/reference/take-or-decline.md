# Take or decline

The provisional call rests on two questions, in this order: **can we do it
well on that date**, and **is it worth more than what the date would earn
anyway**. Each check records the stated need, the venue's limit, the evidence,
and a result: `fits`, `tight`, `exceeds` or `unknown`.

## Capacity

| Check | Stated need | Venue limit and evidence |
|---|---|---|
| Seated | `headcount.max` for a `sit_down`; the guest's stated seating share otherwise | Seats per room in the venue setup |
| Standing | `headcount.max` for a raut or drinks package | Standing capacity per room in setup |
| Kitchen | Plated courses served at once, or platters prepared ahead | Setup or the head chef's statement: combi oven trays, hot holding, plate stock, cold-room space for a raut prepared ahead. **Never estimated by the skill** |
| Staff on the date | What a comparable event needed (its attendance hours) | `list_shifts` for the date; December temps and the Christmas-party season compete for the same people |
| Conflicts | The event's date and hours | `list_events` on the date, other open inquiries for it, and the reservation system (the connector does not see reservations: ask the manager to check) |
| Opening hours | Start and end time | Setup or `get_restaurant_info`: a closed day or an end past closing means extra staff hours and a question |
| Regular trade | Rooms the event takes | `get_revenue` for the same weekday in recent weeks and last year, `get_sales_forecast`: what the evening normally earns |

**Kitchen limits are a question for the manager, not the guest.** Whether the
line can plate 60 mains in ten minutes is the venue's knowledge. Unknown stays
`unknown` with an internal question: *"Zvládne kuchyně 60 hlavních jídel
naráz? V nastavení kapacita kuchyně chybí."*

**An empty shift plan is not "no staff".** Events booked weeks ahead usually
have no rota yet: `unknown`, *"rozpis směn na ten den ještě není"*.

**A hard stop needs a stated fact on both sides**: a stated headcount, date or
time against a recorded limit. 80 seated against a largest room of 50 stops;
"maybe more people" against anything does not.

## Profitability against comparable past events

**Compare against what past events actually cost, not what the price list says
they should.** The price list says a raut costs so much per person; the
comparable says what it did cost, with the overproduction, the extra hour of
service and the broken glasses.

A comparable is a past event of similar type and size at this venue:

- **Revenue**: what the guest actually paid, net, from the venue's invoice or
  the evening's POS bills on the event's table or account.
- **Food and drinks**: invoices for that event, or recipe cost × portions
  actually served from those bills.
- **Staff**: attendance hours on the day attributable to the event ×
  `GASTRO_LABOUR_RATE` (a loaded average, never anyone's wage).
- **Extras**: invoices for decor, music, rentals.

**Hospodskej has no banquet or catering model.** Its "akce" (`list_events`) are
venue events such as festival gigs, with a planned size and an actual size
derived from revenue; they show conflicts, not past offers. Comparables come
from the venue's own offer files and from `data-consolidate` run on each
comparable's business day (sales lines from a POS bill export, invoice lines,
attendance). The connector's revenue is a summary and cannot isolate one
table. Without a POS export, or without a table or account that isolates the
event, say the evening could not be separated from regular trade.

**Cite each comparable with its date and age**, and how it differs: *"Raut
14. 11. 2025, 48 hostů, 13 měsíců starý: suroviny od té doby dražší, bez
veganů."* Count and compute in code (`../../../shared/computed-figures.md`).
**No comparable, no margin estimate**: say *"podobnou akci jsme nenašli,
ziskovost nehodnotím"* rather than producing a figure off nothing.

**Displacement is a cost.** If the salonek is never used on Saturdays, the
event displaces nothing. If it takes the whole venue on a Saturday that
normally earns, by `get_revenue`, a known net amount, the event must beat
that evening's contribution, not zero. This figure is internal, always.

## The provisional call

`take`, `decline`, or `take_with_changes` with the change named: another date,
a raut instead of plated, the salonek on a Thursday, a minimum headcount.
Marked provisional while questions are open, with `would_change_recommendation`
naming each question by number and what the call becomes under which answer.
Every check that could not run is named in `recommendation_reasoning`, because
a call that does not say what it could not check reads like one that checked
everything.

## Proč je odmítnutí výhra

A declined event is not a lost sale when taking it would have cost more than
it brought. Say so when it applies, in plain words:

- **The date already earns.** A December Saturday at full à la carte pays
  without a single quote; an event that contributes less loses money while
  looking profitable on its own sheet.
- **Overload spreads.** Sixty plated mains plus a full dining room means slow
  tickets for everyone, and the regulars write the reviews.
- **The team is finite.** Three extra hours for an already short team before
  Christmas cost more than the labour rate shows: tired people, sick days,
  mistakes.
- **Allergen risk rises with improvisation.** A menu the kitchen has not
  cooked, for a coeliac guest, on a full night, is a risk worth declining.
- **A fast, polite no keeps the guest.** A clear answer within a day, with an
  alternative (another date, a smaller format), is remembered better than a
  late no or a reluctant yes that goes badly.

The manager decides. The skill gives the call, the reasons and the question
that would change it, and records a decline's reason so the next similar
inquiry is decided faster.
