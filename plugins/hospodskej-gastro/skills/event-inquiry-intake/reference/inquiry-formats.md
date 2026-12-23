# How an event inquiry actually arrives

## The five shapes

### 1. An email thread where the requirement is four messages down

Read the whole thread, oldest first. **The latest message is not the
requirement just because it is the latest**: "tak teda v sobotu" in message 5
may answer a question about a different date. Quoted text (`>` lines, "Dne
12. 12. napsal") is not a new statement; cite the message where it was first
written. An internal forward from staff is context, not the guest's words, and
never fills a field.

### 2. A web form

**Forms carry defaults**: "Počet osob: 2" or the first option of a dropdown
may be what the guest left untouched. A value that matches the form's default
and is contradicted or unsupported elsewhere goes on `stated_two_ways` or
becomes a question, never a fact. The "Poznámka" box often holds the real
requirement. Note the submission timestamp: the form may be the older
statement.

### 3. A phone note

Record who wrote it, when, and in whose words. Numbers heard over the phone
get confirmed in the questions ("třicet", or "třináct"?). "Sobota" without a
date is `event_date: null` with the verbatim kept, never the nearest Saturday.
A missing contact role or reply channel goes on `never_stated`.

### 4. A WhatsApp or Messenger screenshot

The sender as displayed, times as shown. Relative times ("včera 18:40") resolve
only against a date visible in the screenshot; otherwise they stay verbatim.
Text cut off at the edge is `nečitelné` for the field it would have filled. A
voice message is listed as a source not read. Photos of a handwritten list are
marked for review where unclear.

### 5. A company PDF brief

Look for the "offer by" deadline, a required offer format, invoicing details
and expected cancellation terms. When the brief went to several venues or is
addressed generically, note it in the reasoning: a tender is decided on price
and speed. A budget is often net; it is still `vat_basis: unstated` unless
written.

## One inquiry, many pieces

Everything goes into one form with several `source_documents`; splitting it
hides that the pieces disagree. The same inquiry sent twice is one inquiry
with two sources, and the duplicate is reported: *"Stejná poptávka přišla
formulářem i e-mailem, zpracováno jako jedna."*

## Answers and revisions

**An answer to our questions revises the same form**, as a new
`source_document` (`kind: answer`) that each changed value cites.

**A revised inquiry that replaces the old one gets a new form with
`supersedes`**, and the old form becomes `superseded`. Signals: the guest calls
it new or revised ("upravená poptávka", "změna plánu"), or both the date and
the format changed. When unsure, ask the manager once; never keep two live
forms for one event.

## Source references

`email:zprava-4` (counted oldest first), `formular-web:Počet osob`,
`telefon:2026-12-17 11:20, zapsal číšník`, `whatsapp-1.jpg:3. bublina`,
`brief.pdf:s2, odst. Strava`, `odpoved-2026-12-21:bod 1`.

A field with no `source_ref` does not go on the form. A value the skill
derived (the day of the week from a date) cites the field it came from.
