# Business day, opening hours and the clock check

Load at Step 4. **This is the highest-risk setting in the plugin**, because a
wrong one produces no error, only wrong numbers that look right.

## Why it matters

A bar open until 02:00 with the day boundary left at midnight books Friday's
last two hours to Saturday. Friday's report looks weak, Saturday's strong; the
Friday closing (filed at 02:30) disagrees with "Friday's" sales; the Saturday
inventura is compared with sales that partly happened on Friday. Every skill
downstream inherits it while looking reasonable.

## Part 1: opening hours

1. **Read before asking.** If `get_restaurant_info` returned an opening-hours
   card, or a document showed hours, ask as confirm or correct, naming the
   source: *"V Hospodském máte pá-so 11:00-01:30. Platí to?"*
2. **Per weekday**, with the real closing time, not the one on the door: *"A
   kdy reálně odchází poslední host v sobotu?"*
3. **Seasons and exceptions**: a terrace with its own hours, a summer beer
   garden, closed Mondays, Silvestr open late, Štědrý den closed. Record them;
   do not average them into one week.

## Part 2: the business-day boundary, asked directly

**Ask it as its own question, in the venue's terms, whatever the hours or a
document suggest.** It is never assumed to be midnight:

*"Když v pátek prodáte pivo v půl druhé ráno, patří ta tržba do pátku, nebo do
soboty? A v kolik hodin podle vás končí jeden provozní den a začíná další?"*

Rules for the answer:

- **The boundary sits after the latest real closing and before the earliest
  opening.** Open until 05:00 with a 04:00 boundary splits a night: say so and
  ask again.
- **Hospodskej keeps its own value**, `day_transition_hour` (whole hours, 0 to
  23, default 0) in the venue settings in the app. The connector does not show
  it, so for a Hospodskej venue ask the manager to check it: *"V aplikaci
  Hospodskej, v nastavení provozovny, je hodina přechodu dne. Máte tam taky
  4:00?"* If it differs, or is still 0 for a venue open past midnight,
  Hospodskej's own closings and reports book after-midnight sales to the next
  day until the manager changes it there. The plugin uses the answered boundary
  and states the difference on every report that compares the two. (Hospodskej
  moves late write-offs back to the closing day within a few hours of closing
  time, but not sales or attendance, so a wrong setting shows as sales and
  write-offs landing on different days.)
- **"Nevím"** is recorded as unknown, the ambiguous hours go on the gaps list,
  and no default is written.

## Part 3: after-midnight sales and closings

1. **Which day do after-midnight sales belong to?** Normally the day the night
   started; record the answer, not the norm.
2. **How many closings, and of what?** *"Kolikrát denně děláte uzávěrku, a
   kolik máte kas a platebních terminálů?"* In Hospodskej a closing can be done
   at any time and its window runs from the previous closing, so one closing
   may cover two days and two closings may share one day. Both are fine; record
   the habit so a skill can tell a missing closing from an infrequent one.
3. **Payment methods and tips**: cash, card, stravenkové karty, paper
   stravenky, poukazy, bank transfer for events; card tips through the
   terminal, cash tips in the drawer or a separate jar until the closing.

## Part 4: source clocks

For each source the venue named:

| Source | Question |
|---|---|
| POS export | Do its times carry a zone or offset, or are they bare local time? Open one file and look |
| Card terminal statement | Does it settle by calendar day, by business day, or at a batch time (*"uzávěrka terminálu ve 23:00"*)? |
| Accounting export | Dates only (normal); no clock to check |
| Hospodskej connector | Prague time, dates `YYYY-MM-DD`; reference clock for the check |

A bare local time with a declared zone is workable. A bare time whose zone
nobody knows is recorded as such; any skill asked to correlate across it
refuses and says why.

## Part 5: the clock check

**Find one bill seen in two places and compare the times.** The declaration
is a claim; this is the test. Candidates, in order:

1. A cancelled bill in the POS export and in `list_cancelled_pos_bills`, which
   gives the bill number and its created and cancelled times to the second.
2. A card payment in the POS export and on the terminal statement (same
   amount, same terminal).
3. The time on the printed POS uzávěrka (Z-report) against the last bill in
   the export.

Convert both with the declared zones, compare, and **report the result,
including zero**: *"Účet 4512: export 23:41, storno v Hospodském 23:41, rozdíl
0 minut."*

| Observed | What it means | What to do |
|---|---|---|
| 0, or within a minute | Declaration consistent | Record as checked, with the date |
| Exactly one or two hours | Export in UTC, or a wrong zone declared | Re-ask Part 4 for that source |
| One hour that matches the DST change | A source ignores summer time | Record and flag; it recurs twice a year |
| A few minutes | The till's or tablet's clock drifts | A real finding; the POS dealer fixes the device time |
| No shared bill | Declared, unverified | Gaps list |

**If the manager insists the clock is right, record the skew anyway.** The
data is evidence and the declaration a claim: *"Export z pokladny jde o hodinu
napřed proti Hospodskému u stejného storna. Zapsal jsem to, jak říkáte, a
rozdíl označil; cokoli, co obě data porovnává po minutách, ho uvede jako
neověřené."*

## What blocks and what defers

Nothing here blocks setup. An unknown boundary, an unchecked clock or missing
seasonal hours go on the gaps list with the skills they limit. The skill that
would produce a wrong answer is the one that stops and says so, not onboarding.
