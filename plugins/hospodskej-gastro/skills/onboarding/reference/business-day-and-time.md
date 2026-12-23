# Business day, opening hours and the clock check

**The highest-risk setting in the plugin**: a wrong one produces no error, only
wrong numbers that look right.

## Part 1: opening hours

1. **Read before asking**: *"V Hospodském máte pá-so 11:00-01:30. Platí to?"*
2. **Per weekday**, with the real closing time: *"A kdy reálně odchází poslední
   host v sobotu?"*
3. **Seasons and exceptions** (a terrace with its own hours, closed Mondays,
   Silvestr) are recorded, never averaged into one week.

## Part 2: the business-day boundary, asked directly

Never assumed to be midnight, whatever the hours or a document suggest:

*"Když v pátek prodáte pivo v půl druhé ráno, patří ta tržba do pátku, nebo do
soboty? A v kolik hodin podle vás končí jeden provozní den a začíná další?"*

- **The boundary sits after the latest real closing and before the earliest
  opening.** Open until 05:00 with a 04:00 boundary splits a night: say so and ask
  again.
- **Hospodskej keeps its own value**, `day_transition_hour` (whole hours, 0 to 23,
  default 0); the connector does not show it, so ask: *"V aplikaci Hospodskej, v
  nastavení provozovny, je hodina přechodu dne. Máte tam taky 4:00?"* If it
  differs, or is still 0 for a venue open past midnight, Hospodskej's own closings
  and reports book after-midnight sales and attendance to the next day until the
  manager changes it there. The plugin uses the answered boundary and states the
  difference on every report that compares the two. Hospodskej moves only late
  write-offs back to the closing day, so a wrong setting shows as sales and
  write-offs landing on different days.
- **"Nevím"** is recorded as unknown, the ambiguous hours go on the gaps list, and
  no default is written.

## Part 3: after-midnight sales and closings

1. **How many closings, and of what?** *"Kolikrát denně děláte uzávěrku, a kolik
   máte kas a platebních terminálů?"* Record the habit, so a skill can tell a
   missing closing from an infrequent one.
2. **Payment methods and tips**: cash, card, stravenkové karty, paper stravenky,
   poukazy, bank transfer; where card and cash tips go until the closing.

## Part 4: source clocks

| Source | Question |
|---|---|
| POS export | Do its times carry a zone or offset, or bare local time? Open one file and look |
| Card terminal statement | Does it settle by calendar day, by business day, or at a batch time (*"uzávěrka terminálu ve 23:00"*)? |
| Accounting export | Dates only; no clock to check |
| Hospodskej connector | Prague time; reference clock for the check |

A bare time whose zone nobody knows is recorded as such; any skill asked to
correlate across it refuses and says why.

## Part 5: the clock check

**Find one bill seen in two places and compare the times**, in this order:

1. A cancelled bill in the POS export and in `list_cancelled_pos_bills`.
2. A card payment in the POS export and on the terminal statement (same amount,
   same terminal).
3. The time on the printed POS uzávěrka against the last bill in the export.

Convert both with the declared zones and **report the result, including zero**:
*"Účet 4512: export 23:41, storno v Hospodském 23:41, rozdíl 0 minut."*

| Observed | What to do |
|---|---|
| 0, or within a minute | Record as checked, with the date |
| Exactly one or two hours: UTC export or a wrong zone | Re-ask Part 4 for that source |
| One hour that matches the DST change: a source ignores summer time | Record and flag; it recurs twice a year |
| A few minutes: the till's or tablet's clock drifts | A real finding; the POS dealer fixes the device time |
| No shared bill: declared, unverified | Gaps list |

**If the manager insists the clock is right, record the skew anyway**: *"Export z
pokladny jde o hodinu napřed proti Hospodskému u stejného storna. Zapsal jsem to,
jak říkáte, a rozdíl označil; cokoli, co obě data porovnává po minutách, ho uvede
jako neověřené."*

## What blocks and what defers

Nothing here blocks setup; the skill that would produce a wrong answer stops.
