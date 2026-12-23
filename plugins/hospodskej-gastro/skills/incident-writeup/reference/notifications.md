# Notifications: guest, supplier, authority

**Three parties, assessed separately, drafted when needed, sent by a
person.** Each assessment is `needed`, `consider` or `not_needed` with its
reason.

**Safety comes before any message.** An allergen reaction or an injury gets
the 155 instruction (`../SKILL.md`, Step 1) before anything is written. A
guest who reported mild symptoms and went home is told, in the reply draft,
to see a doctor if they get worse; the skill never judges how serious
symptoms are.

## The guest

| Situation | Assessment |
|---|---|
| Guest complained | `needed`: a reply or follow-up |
| Guest posted a review | `needed`: a public reply draft, and a private one if a contact is on file |
| Suspect portions were served and the guests can be reached (reservation, delivery order) | `consider`: the owner decides whether to contact them |
| Nothing was served | `not_needed` |

The draft states what was found and what was done, apologises, and proposes
a remedy **for the manager to decide** (*"navrhuji vrátit cenu jídla 289 Kč
s DPH"*). It never denies without evidence (*"u nás to být nemohlo"*), never
diagnoses, never names staff, and never presents a candidate cause as
established. Public replies, and every reply once `root-cause` runs, follow
`../../root-cause/reference/guest-reply-redaction.md`.

## The supplier

`needed` when the goods were or may have been the problem: warm delivery,
damaged or swollen packs, a foreign object the kitchen does not use, wrong
dates. The draft is a reklamace: what was delivered (document number, item,
batch, quantity), what was measured or seen, with which thermometer and when,
photos, what the venue did with the goods, and what it asks for (pick-up,
credit note, explanation).

A complaint window is quoted only from the supplier's terms or order when
read (*"podle obchodních podmínek čl. 6: do 24 hodin"*); otherwise *"lhůtu
pro reklamaci jsem v dokumentech nenašel, ověřte ji"*. The draft does not
declare the supplier guilty: that is `root-cause`'s question and needs a
named person's yes.

## The authority

The regional hygiene station (krajská hygienická stanice, KHS). When guests
report illness after eating, when portions served are suspected unsafe, or when
an inspector is already involved, the assessment is `consider` and the draft
says plainly:

*"Zda a kdy podnik musí věc oznámit KHS, rozhoduje majitel. Doporučuji
ověřit, zda jde o zákonnou povinnost (např. dotazem na KHS nebo u
právníka). Návrh oznámení je níže pro případ, že se rozhodnete ho poslat."*

The skill never states that a duty exists or does not exist unless a
document read in this session says so, and never puts a deadline on an
authority notice from memory. Several guests from unrelated tables reporting
the same symptoms after the same dish is said as such, early.

## Every draft

One per guest and per supplier, on the venue's template when the setup has one,
in its own outbound block (`=== ODPOVĚĎ HOSTOVI — K ODESLÁNÍ ===`,
`=== REKLAMACE DODAVATELI — K ODESLÁNÍ ===`), re-read alone and rejected per
`../../../shared/replies.md`; a staff name also rejects it. Marked `DRŽENO`
with the reason when it cannot go yet (*"čeká na schválení incidentu"*).
`list_suppliers` may hold the supplier's contact.

**Contacts are not copied into records.** The incident notes where a contact
is (*"rezervace Bookio"*), never the phone number or e-mail itself; the
register holds neither.
