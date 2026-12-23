# Scope, then containment

**Containment happens before anyone knows the root cause.**

## Part 1: how much is suspect

**If the cause could have touched the whole batch, the whole batch is suspect
until shown otherwise.**

### Reason from the mechanism outward

| Suspected mechanism | Scope |
|---|---|
| A one-off on one plate (a hair) | That portion, stated as an assumption |
| A cracked GN lid, a chipped bowl | Every portion that passed through that container or tool since it was last seen whole |
| One prep batch | The whole batch, wherever it went, staff meals and takeaway included |
| One delivery | Every pack on that delivery note or invoice, including any already prepped |
| A storage unit above limit | Everything inside since the **last good reading**, not since someone noticed |
| An allergen cross-contact route (shared fryer oil, tongs, a board) | Every dish through that route in the window, not only the one ordered |
| An unchecked thermometer | Every reading it produced since it was last checked |

`scope_reasoning` shows what was assumed: *"Omáčka se vařila jednou várkou
ráno a v pokladně je od 11:00 do 13:40 prodáno 31 porcí jídel, která ji
obsahují. Podezřelých je všech 31 vydaných porcí a zbytek várky, ne jen talíř
od stolu 12."*

### Where traceability is thin, widen

Traceability lives in container labels, the prep list, the delivery note, and
the Hospodskej batch a finished prep or a received invoice creates.

**Hospodskej assigns consumption to batches by rule** (earliest expiry
first), not by which tub the cook actually took. A scope built on it is a
model: set `attribution_basis: fefo_model` and widen to every batch that was
open in the window.

No label, two batches mixed in one tub, a delivery note thrown away: the
scope **widens**, `traceability_complete` is false with the gaps listed, and
when the widened number is still only what can be counted,
`qty_suspect_is_minimum` is true and every printed figure says "nejméně".
Never narrow the scope to make the number smaller.

## Part 2: where it is

Five places. **Every one is addressed every time**, guest side first:

| Place | Where to look | Typical containment | Urgency |
|---|---|---|---|
| `served_to_guests` (eaten or taken away) | POS bills for the dish in the window (`get_revenue` or the export), delivery-platform orders, reservations | Identify tables or orders; prepare guest notices; watch for further complaints | immediate |
| `in_service_now` (pass, hot hold, plates not yet eaten) | Ask the pass; look | Stop service of the dish, pull uneaten plates, 86 it on the POS | immediate |
| `in_prep_or_storage` | Fridges, cold room, prep shelf, freezer; labels | Separate, label *"incident 2026-0042, nepoužívat"*, keep cold | immediate |
| `at_or_returned_to_supplier` | Delivery note, driver, returns | Keep the delivery note; prepare reklamace; agree pick-up | same_day |
| `discarded` | Write-offs, bins | Record weight; keep a labelled sample (where safe) and photos first | routine |

### `checked: false` is not `qty: 0`

`checked: true, qty: 0`: somebody looked, there is none. `checked: false,
qty: null`: nobody has looked. **Not clear, not contained**; the table shows no
number. `served_to_guests` is often the second kind until someone opens the
POS; write it that way rather than leaving it out.

### Sources, owners, changes

Every quantity says where it came from: a POS export with its time range, a
weighed tub, a delivery-note line, a write-off. `owner_role` is a role
("šéfkuchař") or null for the manager to assign; the skill does not guess who
is on shift. A dish to stop selling is handed over as *"označte jídlo Y
v pokladně jako nedostupné"*.
