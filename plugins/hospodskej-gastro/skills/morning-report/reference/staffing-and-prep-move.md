# The move for today, and where it stops

Load this before proposing anything for today. The morning report may end
with one or two moves; this file says what a move is and what it is not.

## What this is not

**It is not rostering and not menu planning.** A plausible re-planned day
that quietly breaks a rest period, a cook's skill or a supplier's cut-off is
worse than nothing, because the manager finds the break at 18:00 with a full
house. So the line is drawn on purpose:

| Out of scope | In scope |
|---|---|
| Re-planning the day's shifts | Moving one shift slot, and tracing what it leaves |
| Choosing who works | Naming the slot (role and time); the manager picks the person |
| Rewriting the menu | Taking one dish off, or pushing one dish to use stock |
| Placing orders | Saying what to order now and why; the order itself is drafted by `reorder` |
| Anything called optimal | Something called checked, with the checks listed |

## The four kinds of move

1. **Move one shift** (posunout směnu). Trigger: the forecast or the
   reservations put the peak where the roster is thin (`get_sales_forecast`,
   `get_day_overview`, `list_shifts`). Move one slot, from and to.
2. **Add a prep batch** (přidat přípravu). Trigger: forecast portions against
   what is prepped and planned (`list_prep_tasks`) and the raw stock it needs.
   Add one batch, in the recipe's batch unit, by a stated time.
3. **Take a dish off** (stáhnout z nabídky, vyprodáno) or push one. Trigger:
   stock for fewer portions than forecast and no delivery before service
   (`list_low_stock`), or stock about to expire (`list_expiring_stock`) that
   one dish uses up. Mark sold out at a stated count, or put the dish on the
   denní nabídka.
4. **Order now** (objednat teď). Trigger: days to stock-out shorter than the
   supplier's lead time (`list_low_stock`, `list_order_suggestions`). Say
   what, roughly how much, from whom, before when.

## What every move contains

Four parts. A move missing one is not offered.

1. **The move**, specific, with its trigger in numbers.
2. **What it costs or displaces**: the hours it leaves thin, the prep it
   delays, the guests who will not get the dish.
3. **What still is not solved.** A move that claims to solve everything is
   the one to distrust most.
4. **What was checked and what was not.** Always the second half.

*"Posunout jednu směnu obsluhy z 15:00–23:00 na 17:00–01:00. Důvod: rezervace
na 19:00–22:00 jsou 64 míst proti obvyklým 40, předpověď špičky 20:00. Mezi
15:00 a 17:00 zůstanou na place dva lidé místo tří; to odpoledne je podle
předpovědi slabé. Zavírání po 23:00 bude mít o člověka víc. Ověřeno: rozpis a
rezervace. Neověřeno: kdo může a chce, odpočinek mezi směnami, smluvní hodiny,
náklad (mzdy konektor nevidí)."*

*"Přidat jednu várku svíčkové (receptura na 20 porcí) do 11:00. Předpověď na
dnes 38 porcí, hotovo 18, v přípravách nic dalšího. Hovězí zadní na skladě
6,2 kg, várka potřebuje 4,0 kg. Neověřeno: kapacita konvektomatu dopoledne,
místo v chladicím boxu, zda kuchař stihne i plánované knedlíky."*

*"Losos: zásoba na 14 porcí, předpověď 22, dodávka až zítra. Návrh: v pokladně
a na denní nabídce označit vyprodáno při 2 zbývajících porcích, nebo objednat
do 10:00 (dodavatel vozí do 14:00 podle karty dodavatele). Neověřeno: dnešní
cena, minimální objednávka, náhradní jídlo a jeho alergeny."*

## One or two, never a plan

A move is proposed per significant exception, not for the day as a whole.
When two moves want the same thing (the same cook, the same oven, the same
afternoon slot), **say that they interact and stop**:
*"Obě úpravy chtějí kuchaře mezi 9:00 a 11:00. Každá zvlášť vychází, spolu ne;
to je rozhodnutí pro vás. Uvádím je zvlášť a střet pojmenovávám."*

## Rules that do not bend

- **Never applied.** The report writes nothing to Hospodskej, the POS or a
  supplier. Each move says where the manager makes it (the shift plan, the
  prep list, the POS sold-out button, the denní nabídka).
- **Nobody is named as at fault.** A thin roster is a planning fact, not a
  person. The slot is named by role and time.
- **No message is sent.** A text to staff about a moved shift is drafted only
  on request, and the manager sends it (`../../../shared/approval-gates.md`).
- **Nothing blocks staff.** No move makes clocking in, serving or filing a
  closing wait for anything.
- **Unattended runs** list moves as *"čeká na schválení"*, `provisional`.

## Degradation

| Available | What happens |
|---|---|
| Forecast, roster, prep list, stock | The move, fully traced |
| Roster but no forecast or reservations | No shift move; the exception is reported with its consequence |
| Forecast but no prep list or stock | No prep or dish move; say which data was missing |
| Nothing for today | **No move, and the report says why**: *"Pro dnešek nic nenavrhuji, chybí předpověď i přípravy."* Silence would read as "nothing needs to change". |
