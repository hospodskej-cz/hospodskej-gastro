# The move for today, and where it stops

## What this is not

**It is not rostering and not menu planning.** A move never re-plans the day's
shifts or rewrites the menu. It names the slot (role and time) and the manager
picks the person. It says what to order now and why; `reorder` drafts the order.
It is called checked, with the checks listed, never optimal.

## The four kinds of move

1. **Move one shift** (posunout směnu), from and to. Trigger: the forecast or
   the reservations put the peak where the roster is thin (`get_sales_forecast`,
   `get_day_overview`, `list_shifts`).
2. **Add a prep batch** (přidat přípravu), one, in the recipe's batch unit, by a
   stated time. Trigger: forecast portions against what is prepped and planned
   (`list_prep_tasks`) and the raw stock it needs.
3. **Take a dish off** (vyprodáno, at a stated count) or push one (denní
   nabídka). Trigger: stock for fewer portions than forecast and no delivery
   before service (`list_low_stock`), or stock about to expire
   (`list_expiring_stock`) that one dish uses up.
4. **Order now** (objednat teď): what, roughly how much, from whom, before when.
   Trigger: days to stock-out shorter than the supplier's lead time
   (`list_low_stock`, `list_order_suggestions`).

## What every move contains

Four parts. A move missing one is not offered.

1. **The move**, specific, with its trigger in numbers.
2. **What it costs or displaces**: the hours it leaves thin, the prep it
   delays, the guests who will not get the dish.
3. **What still is not solved.**
4. **What was checked and what was not.** Always the second half.

*"Posunout jednu směnu obsluhy z 15:00–23:00 na 17:00–01:00. Důvod: rezervace
na 19:00–22:00 jsou 64 míst proti obvyklým 40, předpověď špičky 20:00. Mezi
15:00 a 17:00 zůstanou na place dva lidé místo tří. Ověřeno: rozpis a rezervace.
Neověřeno: kdo může a chce, odpočinek mezi směnami, smluvní hodiny, náklad (mzdy
konektor nevidí)."*

For a prep batch the unchecked half names oven and cold-room capacity and the
cook's time; for a dish or an order, today's price, the minimum order, and the
replacement dish with its allergens.

## One or two, never a plan

A move is proposed per significant exception, not for the day as a whole. When
two moves want the same cook, oven or slot, **say that they interact and
stop**: *"Obě úpravy chtějí kuchaře mezi 9:00 a 11:00. Každá zvlášť vychází,
spolu ne; to je rozhodnutí pro vás."*

## Rules that do not bend

- **Never applied.** Each move says where the manager makes it (the shift plan,
  the prep list, the POS sold-out button, the denní nabídka).
- **Nothing blocks staff**: no move makes clocking in, serving or filing a
  closing wait.

## Degradation

| Available | What happens |
|---|---|
| Roster but no forecast or reservations | No shift move; the exception is still reported |
| Forecast but no prep list or stock | No prep or dish move; say which data was missing |
| Nothing for today | **No move, and the report says why**: *"Pro dnešek nic nenavrhuji, chybí předpověď i přípravy."* |
