# Take or decline

Two questions, in this order: **can we do it well on that date**, and **is it
worth more than what the date would earn anyway**.

## Capacity

| Check | Stated need | Venue limit and evidence |
|---|---|---|
| Seated | `headcount.max` for a `sit_down`; the guest's stated seating share otherwise | Seats per room in setup |
| Standing | `headcount.max` for a raut or drinks package | Standing capacity per room in setup |
| Kitchen | Plated courses served at once, or platters prepared ahead | Setup or the head chef's statement (combi oven trays, hot holding, plate stock, cold-room space). **Never estimated by the skill** |
| Staff on the date | What a comparable event needed (its attendance hours) | `list_shifts` for the date |
| Conflicts | The event's date and hours | `list_events`, other open inquiries for the date, and the reservation system (the connector does not see reservations: ask the manager to check) |
| Opening hours | Start and end time | Setup or `get_restaurant_info`: a closed day or an end past closing means extra staff hours and a question |
| Regular trade | Rooms the event takes | `get_revenue`, `get_sales_forecast` for that evening |

**Kitchen limits are a question for the manager, not the guest**: *"Zvládne
kuchyně 60 hlavních jídel naráz? V nastavení kapacita kuchyně chybí."*

**An empty shift plan is not "no staff"** but `unknown`: *"rozpis směn na ten
den ještě není"*.

**A hard stop needs a stated fact on both sides**: a stated headcount, date or
time against a recorded limit. "Maybe more people" stops nothing.

## Profitability against comparable past events

**Compare against what past events actually cost, not what the price list says
they should.** A comparable is a past event of similar type and size at this
venue:

- **Revenue**: what the guest actually paid, net, from the venue's invoice or
  the evening's POS bills on the event's table or account.
- **Food and drinks**: invoices for that event, or recipe cost × portions
  actually served from those bills.
- **Staff**: attendance hours on the day attributable to the event ×
  `labour_rate` (a loaded average, never anyone's wage).
- **Extras**: invoices for decor, music, rentals.

**Hospodskej has no banquet or catering model.** Its "akce" (`list_events`) are
venue events such as festival gigs; they show conflicts, not past offers.
Comparables come from the venue's own offer files and from `data-consolidate`
run on each comparable's business day. Without a POS export, or a table or
account that isolates the event, say the evening could not be separated from
regular trade: the connector's revenue is only a summary.

**Cite each comparable with its date and age**, and how it differs: *"Raut
14. 11. 2025, 48 hostů, 13 měsíců starý: suroviny od té doby dražší, bez
veganů."* Compute in code (`../../../shared/computed-figures.md`).
**No comparable, no margin estimate**: say *"podobnou akci jsme nenašli,
ziskovost nehodnotím"*.

**Displacement is a cost.** A salonek never used on Saturdays displaces
nothing. An event that takes the whole venue on an evening that normally earns
(`get_revenue`) must beat that evening's contribution, not zero. This figure
is internal, always.

## The provisional call

`take`, `decline`, or `take_with_changes` with the change named: another date,
a raut instead of plated, a minimum headcount. It is provisional while
questions are open, and names each question that would change it and every
check that could not run.

## Proč je odmítnutí výhra

Say so when it applies:

- The date already earns more than the event would contribute.
- Sixty plated mains plus a full dining room means slow tickets for everyone.
- Extra hours for a short team cost more than the labour rate shows.
- A menu the kitchen has not cooked, for a coeliac guest, on a full night, is
  an allergen risk.
- A fast, polite no within a day, with an alternative (another date, a smaller
  format), keeps the guest.

The manager decides. Record a decline's reason for the next similar inquiry.
