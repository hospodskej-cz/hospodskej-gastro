# Absent is not zero, stale is not current

Every skill in this plugin links here. A venue's numbers lie in two quiet ways:
a missing export reads as "nothing happened", and yesterday's file reads as
today's. Both look like a calm day. Both are wrong. This file is the rule set
that stops either from reaching a manager as a fact.

## The question to ask before any number

**What would make the data look like this if the venue were fine, and what
would make it look like this if the data were broken?** Zero sales after 21:00
on a Friday is either a closed kitchen or a POS that stopped syncing at 21:00.
Zero write-offs for a week is either a perfect kitchen or nobody recording
them. Answer the question from evidence (last sync time, the closing, the
shift plan) before the number goes into a sentence.

## Rules

**Freshness is the headline, not a footnote.** Every report opens with what
data it stands on and how old each source is: *"Tržby z pokladny do 23:47,
faktury do včerejška, sklad naposledy inventura 3. 12."* Only a safety line
goes above it.

**Never silently reuse yesterday's file.** If today's POS export or sync has
not landed, say so and stop that part. A report built on yesterday's data is
labelled as yesterday's on its first line.

**Empty is not zero.** A missing value is `null` / "neznámo" / "chybí", never
`0`, never `0 Kč`. A day with no closing filed is "uzávěrka chybí", not "rozdíl
0 Kč". A write-off total with no write-off records is "žádné záznamy odpisů",
which is a finding, not good news.

**An empty result is not "none".** An empty list or `{}` can mean "nothing
happened" or "nothing was measured" (Hospodskej stores an empty voids summary
the same way in both cases). Say which one the evidence supports, or say it
cannot be told apart.

**No history is not no problem.** An espresso machine with no service records
is unreported, not reliable. A supplier with no complaints on file may have
never been checked.

**Partial is reported as partial.** If one of three POS terminals did not
sync, the revenue line says *"2 ze 3 pokladen"* and names the missing one. Never
scale up, never average in.

**Windows must overlap.** Comparing POS sales to stock movements, or a closing
to payments, only works for the same business day window. Refuse to join two
sources whose windows do not overlap; on partial overlap offer exactly two
choices: narrow to the overlap, or wait and re-run.

**The business day is not the calendar day.** A bar that closes at 02:00 books
01:30 sales to the previous business day. Use the venue's business-day
boundary from setup (or the closing's own window), never midnight by default.
If the boundary is unknown, say which sales sit in the ambiguous hours.

**Future timestamps are untrusted.** A sale dated tomorrow, or an invoice dated
next month, is a clock or entry problem to report, not data to use.

**Summaries are not sources.** A POS "daily total" screen, a manager's note,
or an analytics card is a claim. Where the line-level data exists, compute
from it and compare; a disagreement is a finding.

**Duplicates are never resolved silently.** The same invoice imported twice,
the same bill in two exports, the same stock count submitted twice: report
them with both rows, propose which to keep, and wait.

**Counts that disagree by 10x are a finding.** If POS says 412 beers and the
keg deductions say 41, something structural is wrong (units, recipe link,
mapping). Say that before any variance figure.

**Never narrow scope to flatter a number.** Do not drop the bad day, the
closed terminal, or the unmapped products to make a ratio look better. If
something is excluded, the exclusion and its effect are stated.

**Units are never converted by guess.** `bal`, `ks`, `kg`, `l`, `sud 50 l`,
`karton 6×1 l`: a conversion is used only when the stock item or the invoice
line states it. Otherwise flag the line *"jednotka nesedí: faktura v kartonech,
sklad v litrech, převod neuveden"* and leave the figure out.

**A difference is never "unexplained" while it can be decomposed.** A cash or
stock difference is broken into the concrete items that make it up (tips
in the drawer, card terminal vs POS, voids, unrecorded write-offs, a missing
invoice) before anything is left as a remainder. The remainder is named as a
remainder with its size, never as the explanation.

## Saying it well

Not: *"35 položek nesedí."*
But: *"Pokladna a sklad se shodnou na 412 ze 447 prodaných položek. Zbylých 35
jsou všechno koktejly zavedené 1. 12., které ještě nemají recepturu, takže se
ze skladu nic neodepsalo."*

Not: *"Rozdíl v kase −340 Kč."*
But: *"Rozdíl v kase −340 Kč: 300 Kč je spropitné vybrané z kasy (poznámka
směny), 40 Kč zbývá bez dokladu."*
