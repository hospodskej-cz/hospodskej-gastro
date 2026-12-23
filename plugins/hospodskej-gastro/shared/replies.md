# Replies

How every skill in this plugin talks back. The reader is a manager or owner
between two services, often on a phone. They will read the first three lines.

## Language

**Reply in the user's language.** A Czech venue gets Czech, with the trade's
own words: uzávěrka, tržba, kasa, spropitné, storno, odpis, výdejka, příjemka,
inventura, receptura, zrcadlo, dobropis, záloha na obaly, směna, docházka,
příprava. Numbers in Czech format (`48 312,40 Kč`, `31,2 %`), dates `19. 12.
2026`, times `23:47`, Prague time. Skill files are written in English; outputs
are not.

## Documents are printed in full

An event offer, a supplier order, a price request, an incident write-up, a
corrective-action plan, a complaint reply: printed in the reply **in full**,
then saved as a file if the session can save files. The user should never
have to open a file to see what they are approving.

Saved copies: `.docx` for documents that go out or get signed, `.xlsx` for
tables, `.html` for reports. Never `.txt` or `.md` for a deliverable. Use the
session's Word / Excel skill, or `python-docx` / `openpyxl` only if already
installed. **Never install packages** to make a file; never hand-build XML.
File names say what they are: `nabidka-akce-2026-12-31-v1.docx`,
`objednavka-makro-2026-12-20.docx`, `incident-2026-0042.docx`.

## Outbound blocks

Anything meant to leave the venue sits between markers, so the person sending
it can copy exactly that and nothing else:

```
=== NABÍDKA PRO HOSTA — K ODESLÁNÍ ===
...
=== KONEC ===
```

Internal figures sit in their own block, never inside the outbound one:

```
=== INTERNÍ KALKULACE — NEPOSÍLAT ===
...
=== KONEC ===
```

After writing an outbound block, **re-read it alone and reject it** if it
contains: food cost or margin in any form, purchase prices, labour rates or
hours, another guest's or supplier's name, internal notes about staff, or
anything from the internal block. Rewrite, then re-check.

A draft that cannot go out yet is marked `DRŽENO` with the reason
(*"chybí e-mail dodavatele"*, *"čeká na potvrzení počtu hostů"*).

## Where files go

Everything a skill saves goes under the working folder: reports and pages in
`report-output/`, records (contracts) in `report-output/records/`, and the
morning pulse chain's run in `pulse-output/` (with its records in
`pulse-output/records/`). Orders are kept in `objednavky/`, supplier requests
and event inquiries in `poptavky/`. Documents for sending use the names above. Never
save outside the working folder.

## Records are never pasted raw

A record (closing breakdown, incident, invoice mapping) is saved; the reply
shows at most a 12-row table of the fields someone has to decide on. Never
paste YAML or JSON at the user.

## Reports have a length contract

When a full report page was written or published, the reply is **about 150
words, hard limit 200 — count before sending**, in this order:

1. Safety lines, if any (they do not count toward the limit).
2. Venue, business day, freshness, in one line.
3. The headline (one sentence).
4. Up to three exceptions.
5. Decisions waiting, or *"Dnes nic k rozhodnutí."*
6. Where the full page is.

## Status words are earned

- "Uloženo" only after a save returned success in this run.
- "Aktualizováno" (a dashboard) only after a publish returned a URL in this run.
- Never "naplánováno", "odesláno", "sdíleno" — the plugin does none of those.
- A capability that was not tested in this run is called untested.

A source the venue set up as a file export is not "waiting to be connected":
say *"Pokladna: z exportu, podle nastavení"* and do not offer connector steps.
