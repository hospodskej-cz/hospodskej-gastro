# Scope, then containment

Two steps in that order, because the scope decides how much containment has
to go and find. **Containment happens before anyone knows the root cause**:
the point is to stop the next plate, not to explain the last one.

## Part 1: how much is suspect

The amount somebody found is almost never the amount that is suspect. One
guest finds a sliver of plastic; the question is what else the same cause
could have reached. **If the cause could have touched the whole batch, the
whole batch is suspect until shown otherwise.**

### Reason from the mechanism outward

| Suspected mechanism | Scope |
|---|---|
| A one-off on one plate (a hair, a dropped garnish) | That portion, stated as an assumption |
| A cracked GN lid, a chipped bowl, a broken blade guard | Every portion that passed through that container or tool since it was last seen whole |
| One prep batch (a sauce, a marinade, a tartare base) | The whole batch, wherever it went: the line, the hot hold, staff meals, takeaway |
| One delivery | Every pack on that delivery note or invoice, including any already prepped |
| A storage unit above limit | Everything inside since the **last good reading**, not since someone noticed |
| An allergen cross-contact route (shared fryer oil, tongs, a board) | Every dish through that route in the window, not only the one ordered |
| An unchecked thermometer | Every reading it produced since it was last checked |

### Show the reasoning

`scope_reasoning` is required because the number alone does not say what was
assumed, and a one-plate cause and a whole-batch cause point at different
root causes:

> *"Omáčka se vařila jednou várkou ráno a v pokladně je od 11:00 do 13:40
> prodáno 31 porcí jídel, která ji obsahují. Podezřelých je všech 31 vydaných
> porcí a zbytek várky, ne jen talíř od stolu 12."*

### Where traceability is thin, widen

Traceability in a venue lives in a few places: the label on a container
(what, prep date, use-by), the prep list, the delivery note, and in
Hospodskej the production batch a finished prep creates (its expiry is the
prep date plus the recipe's shelf-life setting) and the batch a received
invoice creates.

**Hospodskej assigns consumption to batches by rule** (earliest expiry
first), not by which tub the cook actually took. A scope built on it is a
model: set `attribution_basis: fefo_model` and widen to every batch that was
open in the window.

No label, two batches mixed in one tub, a delivery note thrown away: the
scope **widens**, `traceability_complete` is false with the gaps listed, and
when the widened number is still only what can be counted,
`qty_suspect_is_minimum` is true and every printed figure says "nejméně".
Never narrow the scope to make the number smaller; that is how one bad plate
becomes a table of ill guests.

## Part 2: where it is

Five places. **Every one is addressed every time**, guest side first:

| Place | Where to look | Typical containment | Urgency |
|---|---|---|---|
| `served_to_guests` (eaten or taken away) | POS bills for the dish in the window (`get_revenue` or the export), delivery-platform orders, reservations | Identify which tables or orders; prepare guest notices; watch for further complaints | immediate |
| `in_service_now` (pass, hot hold, plates not yet eaten) | Ask the pass; look | Stop service of the dish, pull uneaten plates, 86 it on the POS | immediate |
| `in_prep_or_storage` | Fridges, cold room, prep shelf, freezer; labels | Separate, label *"incident 2026-0042, nepoužívat"*, keep cold | immediate |
| `at_or_returned_to_supplier` | Delivery note, driver, returns | Keep the delivery note; prepare reklamace; agree pick-up | same_day |
| `discarded` | Write-offs, bins | Record weight; keep a labelled sample and photos first, where it can be kept safely apart | routine |

### `checked: false` is not `qty: 0`

- `checked: true, qty: 0`: somebody looked, there is none. The table says
  *"0 (zkontrolováno)"*.
- `checked: false, qty: null`: nobody has looked. **Not clear, not
  contained.** The table says *"nezkontrolováno"* and shows no number.

`served_to_guests` is often the second kind until someone opens the POS.
Write it that way rather than leaving it out.

### Every quantity says where it came from

A POS export with its time range, a weighed tub, a delivery-note line, a
write-off. Someone will have to go and stand in front of that quantity.

### Owners are roles, and nobody is blocked

`owner_role` is a role ("šéfkuchař", "vedoucí baru") or null for the manager
to assign; the skill does not guess who is on shift. Containment stops food,
never a person: no step makes a cook wait to clock in or stops a closing
from being filed.

### Changes in Hospodskej are handed over

The connector is read-only. A discarded quantity becomes *"zapište odpis
položky X, N kg, poznámka „incident 2026-0042""*; a dish to stop selling
becomes *"označte jídlo Y v pokladně jako nedostupné"*. The manager makes
the change.
