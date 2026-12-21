# How an event inquiry actually arrives

**There is no standard format, and that is the problem this skill solves.** In
one December week a venue gets all five of these, usually while the kitchen is
busiest.

## The five shapes

### 1. An email thread where the requirement is four messages down

Read the whole thread, oldest first. Cite the message each field came from
(`email:zprava-4`). **The latest message is not the requirement just because
it is the latest**: "tak teda v sobotu" in message 5 may answer a question from
message 3 about a different date. Quoted text (`>` lines, "Dne 12. 12. napsal")
is not a new statement; cite the message where it was first written. An
internal forward from staff ("šéfe, to je ta firma z loňska") is context, not
the guest's words, and never fills a field.

### 2. A web form

Field names are the form's own. **Forms carry defaults**: "Počet osob: 2" or
"Typ akce: Raut" as the first option of a dropdown may be what the guest left
untouched. A value that matches the form's default and is contradicted or
unsupported elsewhere goes on `stated_two_ways` or becomes a question, never a
fact. The free-text "Poznámka" box often holds the real requirement. Note the
submission timestamp: a form sent the evening before an email may be the older
statement.

### 3. A phone note

Written by whoever picked up: who, when, and in whose words. A waiter's
"30 lidí, sobota, raut, volat zpět" is the note-taker's summary. Numbers heard
over the phone get confirmed in the questions ("třicet", or "třináct"?). "Sobota"
without a date is `event_date: null` with the verbatim kept, never the nearest
Saturday. The contact role and a reply channel are usually missing; both go on
`never_stated`.

### 4. A WhatsApp or Messenger screenshot

The sender as displayed, times as shown. Relative times ("včera 18:40") resolve
only against a date visible in the screenshot; otherwise they stay verbatim.
Text cut off at the edge is `nečitelné` for the field it would have filled. A
voice message in the screenshot was not heard: list it as a source not read.
Photos of a handwritten list (menu wishes, a seating plan) are read like a
document and marked for review where unclear.

### 5. A company PDF brief

Procurement style: an "offer by" deadline, a required offer format ("ve třech
variantách menu"), invoicing details (IČO, cost centre), cancellation terms
the company expects, sometimes a floor plan. **It may have gone to several
venues at once**: when the brief says so or is addressed generically, note it
in the reasoning, because a tender is decided on price and speed. A budget in a
company brief is often net; it is still `vat_basis: unstated` unless written.

## One inquiry, many pieces

**Everything one guest sent about one event is one inquiry with several
`source_documents`.** The brief, its covering email, a follow-up with menu
wishes and the web form the assistant filled in the same evening are one form.
Splitting them loses the fact that they disagree, which is often the most
useful finding (the form says 60, the email 40-50).

**The same inquiry sent twice** (web form and email, or two staff forwarding
it) is one inquiry with two sources, never two. Per
`../../../shared/absent-is-not-zero.md`, a duplicate is reported, not silently
merged: *"Stejná poptávka přišla formulářem i e-mailem, zpracováno jako jedna."*

## Answers and revisions

**An answer to our questions revises the same form**: it is a new
`source_document` (`kind: answer`), each value cites it, and `answers_received`
records which question numbers it answered.

**A revised inquiry that replaces the old one gets a new form with
`supersedes`**, and the old form becomes `superseded`. Signals: the guest calls
it new or revised ("upravená poptávka", "změna plánu"), or both the date and
the format changed (a Friday sit-down for 40 becomes a Saturday raut for 70).
When unsure, ask the manager once; never keep two live forms for one event,
because two offers for the same evening at different prices is how a venue
ends up arguing with its own guest.

## Source references

Keep them short and checkable:

| Shape | `source_ref` example |
|---|---|
| Email | `email:zprava-4` (counted oldest first) |
| Web form | `formular-web:Počet osob` |
| Phone note | `telefon:2026-12-17 11:20, zapsal číšník` |
| Screenshot | `whatsapp-1.jpg:3. bublina` |
| PDF brief | `brief.pdf:s2, odst. Strava` |
| Guest answer | `odpoved-2026-12-21:bod 1` |

A field with no `source_ref` does not go on the form. A value the skill
derived (the day of the week from a date) cites the field it came from.
