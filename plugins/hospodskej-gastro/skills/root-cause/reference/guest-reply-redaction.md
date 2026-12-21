# The guest reply and its redaction diff

The internal findings and the reply a guest receives are different
documents, and **the difference between them is shown and approved, never
applied quietly**. The manager approves the diff, not just the clean reply:
reading a polished reply says nothing about what was taken out, and the risk
runs both ways (something internal left in, or something the guest is owed
taken out).

## What stays inside the venue

| Category | Examples |
|---|---|
| Staff | Names, shifts by name, who was on receiving, who served the table |
| Internal money | Food cost, purchase prices, the value written off, what the incident cost |
| Supplier detail | The supplier's name and terms, unless the manager decides the guest should know |
| Other guests | Any other table, review or complaint found in the history search |
| Internal notes | Candidate causes still being tested, the corrective-action owners, the register |
| Health detail | Anything about the guest's health beyond what they told us themselves |

**Staff names come out by default and stay out.** A guest needs to know that
a step was missed and has been changed, not who was on shift.

## What must survive

Redaction is not softening. The reply keeps:

- **What was found**, in plain words: *"V jídle byl úlomek modrého
  plastu z víka gastronádoby."* Not *"došlo k drobné nesrovnalosti"*: that is
  a different and untrue claim.
- **What was done** at once (the dish stopped, the batch set aside, the
  containers checked).
- **What is being changed**, without promising a result before the
  effectiveness check.
- **The apology**, without conditions.
- **A remedy proposed for the manager to decide**, marked as a proposal in
  the internal block: *"Návrh: vrátit cenu jídla 289 Kč s DPH a pozvat na
  večeři."* A refund or voucher is made by a person in the POS; the skill
  never commits the venue to it.

It also **must not overclaim**: a candidate cause is not written as
established (*"příčinu stále ověřujeme"*), and the reply never contradicts the
register (no *"nikdy se nám to nestalo"* when the history search found an
earlier case). For a suspected illness it never diagnoses and never denies;
it suggests seeing a doctor if symptoms continue.

## The diff is the deliverable

Shown side by side in the internal block, every change with its reason:

| Kde | Interní znění | Odpověď hostovi | Proč |
|---|---|---|---|
| Co se stalo | "úlomek víka GN 1/3; stížnost u stolu 12 převzala servírka Jana ve 20:15" | "úlomek víka gastronádoby; vaši stížnost jsme převzali ve 20:15" | Zaměstnanec |
| Co jsme udělali | "vyřazeno 14 porcí, odpis 1 960 Kč" | "zbytek jídla jsme stáhli z prodeje" | Interní náklady |
| Příčina | "kandidát 1: prasklá víka bez kontroly (zatím neověřeno)" | "příčinu ověřujeme; víka už kontrolujeme denně" | Neověřený kandidát |
| Omluva | beze změny | beze změny | |
| Náprava | "návrh: vrátit 289 Kč" | (doplní manažer po rozhodnutí) | Rozhoduje manažer |

### Removal requests are recorded, including refused ones

*"Vyhoď z odpovědi, že jsme to stáhli z prodeje, ať to nevypadá zle"* is a
removal request. If removing it would soften the finding, it is refused, and
the diff records: who asked (role), what, refused, why. A refusal that lives
only in the chat is invisible to whoever approves the reply later. If the
reply is still blocked (incident not approved), the entry goes into a
*"Čekající záznam úprav"* now, so it is not lost.

### Do not redact into nonsense

If taking the supplier's name out leaves the reply saying nothing about
where the problem came from, that is the manager's decision: say so in the
diff and let them choose.

## Public replies (Google and other reviews)

A review reply is public content: drafted here, **posted by a person**. It
never names staff, never repeats the guest's health details or full name
beyond what they posted, never argues facts in public, and invites the guest
to get in touch privately. The private reply, when a contact is on file, can
say more.

## The gate and the block

The reply sits in `=== ODPOVĚĎ HOSTOVI — K ODESLÁNÍ ===` … `=== KONEC ===`,
on the venue's template when there is one. After writing it, re-read the
block alone and reject it if it contains a staff name, a cost, a purchase
price, another guest, or anything from the internal block
(`../../../shared/replies.md`). Nothing is sent until the manager has
reviewed the diff and a person sends it.
