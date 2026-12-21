# Notifications: guest, supplier, authority

**Three different parties, assessed separately, drafted when needed, sent by
a person.** No send tool is called, even when one exists in the session
(`../../../shared/approval-gates.md`). Each assessment is `needed`,
`consider` or `not_needed` with its reason, so the manager sees that each
party was thought about, not skipped.

## Safety comes before any message

An allergen reaction or an injury is handled before anything is written:

*"Má-li host potíže s dýcháním, otok rtů nebo jazyka, vyrážku po celém těle
nebo kolabuje, volejte 155 a řiďte se pokyny dispečera."*

Then the record, then the messages. A guest who reported mild symptoms and
went home is told, in the reply draft, to see a doctor if they get worse; the
skill never judges how serious symptoms are.

## The guest

| Situation | Assessment |
|---|---|
| Guest complained in person, by phone, by e-mail | `needed`: a reply or follow-up |
| Guest posted a review | `needed`: a public reply draft, and a private one if a contact is on file |
| Suspect portions were served and the guests can be reached (reservation, delivery order) | `consider`: the owner decides whether to contact them |
| Nothing was served | `not_needed` |

The draft states what was found and what was done, apologises, and proposes
a remedy **for the manager to decide** (*"navrhuji vrátit cenu jídla 289 Kč
s DPH"*; a refund is made by a person in the POS). It never denies without
evidence (*"u nás to být nemohlo"*), never diagnoses, never names staff, and
never presents a candidate cause as established. A public review reply never
repeats the guest's health details or name beyond what they posted
themselves; it invites them to get in touch privately.

When `root-cause` runs, the guest reply goes behind its redaction diff
(`../../root-cause/reference/guest-reply-redaction.md`).

## The supplier

`needed` when the goods were the problem or may have been: warm delivery,
damaged or swollen packs, a foreign object of a kind the kitchen does not use,
wrong dates. The draft is a reklamace: what was delivered (delivery note or
invoice number, item, batch, quantity), what was measured or seen, with
which thermometer and when, photos attached, what the venue did with the
goods, and what it asks for (pick-up, credit note, explanation).

A complaint window is quoted only from the supplier's terms or order when
read (*"podle obchodních podmínek čl. 6: do 24 hodin"*); otherwise *"lhůtu
pro reklamaci jsem v dokumentech nenašel, ověřte ji"*. Never a guessed
window. The draft states facts and asks; it does not declare the supplier
guilty, which is `root-cause`'s question and needs a named person's yes.

## The authority

The regional hygiene station (krajská hygienická stanice, KHS) supervises
catering. When guests report illness after eating, when portions served
are suspected unsafe, or when an inspector is already involved, the
assessment is `consider` and the draft says plainly:

*"Zda a kdy podnik musí věc oznámit KHS, rozhoduje majitel. Doporučuji
ověřit, zda jde o zákonnou povinnost (např. dotazem na KHS nebo u
právníka). Návrh oznámení je níže pro případ, že se rozhodnete ho poslat."*

The skill never states that a duty exists or does not exist unless a
document read in this session says so, and never puts a deadline on an
authority notice from memory. Several guests from unrelated tables reporting
the same symptoms after the same dish is said as such: it is the signal an
owner most needs to see early.

## Every draft

- Sits in an outbound block (`=== REKLAMACE DODAVATELI — K ODESLÁNÍ ===` …
  `=== KONEC ===`), separate from the internal notes.
- Is re-read alone and rejected if it contains a staff name, purchase
  prices, food cost, another guest's details, or anything from the internal
  block (`../../../shared/replies.md`).
- Goes out on the venue's template or letterhead when the setup has one.
- Is marked `DRŽENO` with the reason when it cannot go yet: *"chybí kontakt
  na hosta"*, *"čeká na schválení incidentu"*, *"chybí e-mail dodavatele"*.
  `list_suppliers` may hold the supplier's contact.
- One draft per guest and per supplier; one guest never appears in another's
  message.

**Contacts are not copied into records.** The incident notes where a contact
is (*"rezervace Bookio"*), never the phone number or e-mail itself, and the
register holds neither.
