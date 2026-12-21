# Gastro domain

What every skill assumes about a restaurant, café or bar. Written from what
the Hospodskej product had to learn the hard way in real Czech venues.

## Venue setup

**First, find the venue setup.** Every skill starts here, before reading any
data:

1. If the session has an artifact tool, look for the private page
   **"Nastavení podniku: <venue>"** (exact title). It holds the setup profile
   and, under `## Dashboards`, the URLs of the live pages.
2. Else look for `venue-setup.md` in the working folder, then
   `CLAUDE.local.md` / project memory, and say once which one was used.
3. If the Hospodskej connector is live, `get_restaurant_info` fills what the
   setup does not say (name, opening hours, modules). The setup wins where
   they disagree, and the disagreement is reported.
4. No setup at all: run with what the request and the data say, state every
   assumption, and suggest `onboarding` once, at the end.

Rates live separately and privately (secrets-and-rates.md). The setup page is
shareable and never holds rate values.

## The business day

**A business day is not a calendar day.** It runs from the venue's opening
to its closing, which for a bar is often after midnight. Hospodskej defines it
as Prague time plus a per-venue day-transition hour, and a closing covers the
window from the previous closing to this one (it can span midnight or several
days). Rules:

- Use the boundary from setup, or the closing window when one exists.
- Sales between midnight and the boundary belong to the previous business day.
- A day with two closings (split shifts, two cash drawers) is still one
  business day; a closing that spans two days is reported as such.
- Trading days that no closing covers are a finding ("den bez uzávěrky"), not
  a zero day.
- All times are Prague time (`Europe/Prague`), with the zone stated.

## Money

- Currency Kč (CZK). Always say whether an amount is `s DPH` (gross) or
  `bez DPH` (net). Revenue in reports is net unless stated.
- **VAT rates come from the POS product setup or the accountant, never from
  memory.** They changed in 2024 and may change again; alcohol and food may
  differ.
- Tips (spropitné) are not revenue. Card tips arrive through the terminal;
  cash tips may sit in the drawer. Both must be visible in a closing.
- Vouchers (poukazy) sold are a liability, not revenue; vouchers redeemed are
  a payment method.
- Deposits on returnable packaging (zálohy na obaly: crates, kegs, CO2
  cylinders) are not cost of goods; a returned crate is a credit, not a sale.
  (Hospodskej does not model deposits: it sets deposit and freight lines aside
  when reading an invoice, so they never reach stock value.)
- Staff meals (personální strava) and owner consumption are stock out, at
  cost, with a note that says so, never hidden in waste.

## Stock

- A stock item has one **base unit** (g/kg, ml/l, ks, bal, porce). Only
  mass and volume convert by themselves; anything counted in pieces, packs or
  portions needs a conversion stated on the item or the invoice line. Invoices
  arrive in pack units (karton, bal, sud, přepravka). Never guess a conversion.
- The POS sells **products**; recipes link products to stock items. A sale
  deducts stock through the product's recipe (with its waste factor); a
  product with no recipe deducts nothing, or 1:1 when it is linked straight to
  a stock item. **A product with no recipe or link is the most common cause of
  a "missing" variance.**
- The source of a POS deduction is the order line's product. Check that
  mapping before blaming the kitchen: a mirror view or import can map a
  product to the wrong recipe.
- The **zrcadlo** (mirror) is the quick spot count used at bar handovers:
  sold by count = opening count + received − issued − counted now, compared
  with what the POS sold. Hospodskej values it **at the sale price including
  VAT** (a manual sale price first, then the realised receipt price, then the
  button price, then the price through the recipe), never at purchase price,
  because a missing bottle cost the venue a lost sale. Cost-price valuation is
  a separate, labelled figure. Small differences (Hospodskej uses 2 % or 50 Kč)
  are tolerance, not findings.
- A full **inventura** sets book stock to the count; its variance is measured
  and reported, not explained away.
- Write-offs (odpisy) should say why: spoiled, expired, broken, preparation
  loss, staff meal, owner use, tasting, returned to supplier. Hospodskej stores
  a free-text note and an optional photo, not a reason list, so a classification
  read from the note is labelled as read, not recorded. A write-off with no
  note and no photo is a finding. A write-off with no known cost is valued as
  unknown, never 0 Kč.
- Draught beer: a keg's yield is never 100 %. Line cleaning, foam and the
  last litre are real losses; the venue's measured yield (if in setup) is
  used, never an invented one.

## The closing (uzávěrka)

A closing reconciles what the drawer and terminals hold against what the POS
says was paid, for one window. In Hospodskej:

- **Cash sales** = revenue − card − QR/Qerko − meal vouchers − bank transfer −
  other configured methods. Payment methods a venue has not configured are
  "nenastaveno", not zero.
- **Expected cash** = cash sales + opening float − payouts/expenses + deposits
  into the drawer + the closer's chosen write-off deduction − card tips paid out
  in cash − cash on "fictitious" tables (a delivery platform's table, the
  owner's table) − cash of products kept in their own drawer, and, when the
  venue turned it on, the mirror difference.
- **Opening float** comes from the previous closing's counted cash, else the
  morning count, else the configured float. A missing base is a difference
  item of its own.
- **Cash operations** (advance, purchase, payout, deposit): pending and
  approved ones count, rejected ones do not, and a pending one never blocks a
  closing.
- **A surplus is treated as tips**; a shortfall over 1 Kč is a mismatch.
- **Voids and cancelled bills are information**, never part of the cash
  equation, but a pattern in them is worth a line.

**A closing difference is never left "unexplained".** It is decomposed into
concrete items (a rejected cash operation, the mirror difference, a missing
opening base, tips kept in the drawer, terminal vs POS, wrong change, an
unrecorded expense, a card bill keyed as cash) before anything is called a
remainder, and the remainder is shown with its size and labelled "Chybí v
kase" or "Přebývá v kase". The closer's own explanation (a closed set: tip in
cash, card terminal mismatch, wrong change, unrecorded expense, unknown) and
**the manager's notes are context, not errors**: never flag a note as a
problem. Approving a mismatched closing needs a manager note; a later manual
correction carries a reason and an audit trail.

## People

- Roles: employee (staff), manager, owner, plus the kiosk (a shared device
  where staff sign in with a PIN). Owners and managers see money; staff see
  their own shifts and tasks.
- **Nothing blocks staff.** A proposed process may remind, report or follow
  up; it may not stop someone from clocking in, filing a closing, or serving.
- Labour cost comes from a loaded hourly rate in setup or environment, never
  from an individual's wage (the connector does not expose wages).
- **No one is named as a suspect.** Differences concentrated in one shift are
  reported as such, for the manager to look at in person.

## Food safety

- HACCP-based procedures are a legal duty for food businesses in the EU
  (Regulation (EC) No 852/2004). Allergen information covers the 14 allergens
  of Regulation (EU) No 1169/2011. **Cite the venue's own HACCP plan, SOP or
  wiki article at the version in force**; cite a regulation only from a
  document that was actually read. Never assert a requirement that cannot be
  located: mark it `requirement_not_located` and ask.
- Hospodskej does not keep temperature logs or HACCP records; it offers a
  hygiene checklist catalogue and an HACCP area in the wiki. Temperature and
  cleaning evidence therefore comes from the venue's own sheets, probes or
  photos, and its absence is stated, not assumed fine.
- Typical control points: delivery temperature, cold holding, hot holding,
  cooling, reheating, allergen separation, cleaning, pest control.
- Safety leads: an allergen exposure, a cold room above limit, a gas smell or
  an electrical fault is stated first, as an instruction, before analysis.

## Vocabulary (Czech → meaning)

| Czech | Meaning |
|---|---|
| uzávěrka | daily closing / cash-up |
| tržba | revenue (sales) |
| kasa, šuplík | cash drawer |
| storno | void / cancelled item or bill |
| spropitné | tip |
| odpis | write-off |
| příjemka / výdejka | goods-in note / goods-out note |
| inventura | stock count |
| zrcadlo | stock mirror (theoretical vs counted) |
| receptura, normování | recipe, recipe yields |
| dobropis | credit note |
| zálohy na obaly | packaging deposits |
| směna, docházka | shift, attendance |
| přípravy | prep tasks |
| obsazenost, kryty | covers |
| průměrná útrata | average spend per bill/cover |
| polední menu | lunch menu |
| raut, firemní akce | buffet, corporate event |
