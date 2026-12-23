---
name: event-inquiry-to-quote
description: "Runs Chain 1 end to end: reads an event inquiry, checks capacity, drafts the questions back, gives a provisional take / decline, pulls the cost history of comparable events, costs the proposed menu at prices actually paid, and drafts the guest offer with a separate internal calculation. Four gates: the manager sends the questions, confirms take or decline, confirms menu, headcount and allergen handling, and releases the offer. Pauses for days while the guest answers, saves its state in the intake form and the venue setup so a new chat resumes where it stopped, and never drafts an offer in the same pass as the questions it depends on. Use when someone says \"vyřiď tu poptávku až po nabídku\", \"udělej z poptávky nabídku\", \"celá akce od poptávky\", \"host odpověděl, pokračuj\", \"event inquiry to quote\", \"take this inquiry all the way to an offer\"."
compatibility: "Requires none. Chains event-inquiry-intake, data-consolidate, recipe-costing and event-quote, and reads whatever they read: the Hospodskej connector where live (list_events, list_shifts, get_revenue, get_recipe, list_invoices, get_stock_item), else the pasted inquiry, POS and invoice exports and the venue's past offers, every missing piece labelled. Nothing reaches the guest without the manager releasing it. Resumable from the venue setup's ## Otevřené poptávky."
---

# Event Inquiry to Quote

Chain 1. `event-inquiry-intake` → `data-consolidate` → `recipe-costing` →
`event-quote`.

**This chain does not run in one sitting.** Steps 1 to 4 happen when the
inquiry lands; then it waits, often days, for the guest and the manager; then
it costs and drafts.

**Every step runs through its member: load the member's SKILL.md before the
step.** A chain that works from memory of its members drops their rules.

## Inputs

**First, find the venue setup** as `../../shared/gastro-domain.md` *Venue
setup* says, and read `## Otevřené poptávky`: if this inquiry is there, resume
it at its `paused_at_step` (see *Resuming*).

## The steps

**1. The inquiry arrives.** Load `../event-inquiry-intake/SKILL.md`; it runs
steps 1 to 4. **Guest answers re-enter here.**

**2. Capacity check.** **A hard stop on stated facts ends the sequence here**,
before anything is asked; the manager may override.

**3. Questions to the guest**, as a sendable Czech email. **Gate G1.** The
stale clock starts when the manager says they sent it.

**4. Provisional take / decline**, naming the question that would change it.
**Gate G2.**

**Then the chain stops**, and says so: *"Zastaveno po kroku 4, u bran G1 a G2:
otázky jsou připravené k odeslání, doporučení je předběžné. Kroky 5 až 9
poběží, až host odpoví, nebo až řeknete, že máme nabídnout s otevřenými
otázkami jako předpoklady."* **No offer, no price, no menu proposal reaches the
manager in the same pass as the questions it depends on**, even when the
request was "rovnou až po nabídku".

**5. Cost history of comparable events.** Load `../data-consolidate/SKILL.md`
and run it on each comparable's business day (that evening's bills from a POS
export, its invoices, attendance hours). Hospodskej has no banquet model, so
the venue's past offers name the comparables. Feeds drinks consumption and
staff hours.

**6. Cost the proposed menu.** Load `../recipe-costing/SKILL.md`. One
recipe-cost record per dish and drink proposed, from the guest's wishes and the
venue's event menus in setup, per guest group (the vegan plate is its own
record).

**7. Gate G3: menu, headcount and allergen handling confirmed.** Show the menu
per guest group, the headcounts to be priced, and exactly how each stated
allergen and diet will be handled (*"bezlepkový talíř pro 1 osobu, připravený
zvlášť; celiakie potvrzena hostem 21. 12."*). **A yes covers what was shown and
only that**; "jako minule" is not a yes until last time's menu is shown.
Record `g3_confirmation` with who and when.

**8. The offer.** Load `../event-quote/SKILL.md`: the guest offer and the
internal calculation, every headcount re-computed.

**9. Gate G4: the manager releases the offer.** Record `offer_ref`.

## Gates

Per `../../shared/approval-gates.md`:

| Gate | Where | What it protects |
|---|---|---|
| G1 | Step 3 | The manager sends the questions. No email leaves on anyone's behalf |
| G2 | Step 4 | Take or decline is the manager's call, made before any costing |
| G3 | Step 7 | The menu, the headcounts and the allergen handling priced are the ones the manager saw and confirmed |
| G4 | Step 9 | Nothing reaches the guest until the manager releases it, every version |

**Asked where sign-off is needed, answer with this table.** Every stop names
its gate and step: *"Zastaveno u brány G3, krok 7: čekám na potvrzení menu
a počtu hostů."*

## Resuming

**State lives in the intake form, never in the chat.** On every pause, save the
form and its line under `## Otevřené poptávky`, per
`../../shared/contracts/event-intake-form.md`. A new chat reads the line,
opens the form, continues at `paused_at_step`, and its first line says so:
*"Navazuji na POP-20261217-01, zastavenou u brány G3."*

Re-entry rules:

- **Guest answers re-enter at step 1.** If the call flips, the earlier G2
  lapses and is asked again.
- **A headcount change re-runs costing and G3** (steps 6 to 8).
- **A price counter never reopens the menu** unless the guest changed the
  menu. It is an `event-quote` revision with a change record, then G4.
- **A menu change by the guest** re-runs steps 6 to 9.
- **A revised inquiry** (`supersedes`) resumes against the new form; no gate
  carries over from the old one.
- **Silence** surfaces the inquiry as stale. It is never closed, declined or
  released on a timeout.

## Output

What the members produce, in order, documents printed in full
(`../../shared/replies.md`).

## Edge cases and failure modes

- **The manager declines at G2**: the chain ends; a decline email is drafted
  on request; the line moves to `## Uzavřené poptávky` only on their word.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Each member takes its file route; each gap named |
| Comparable events | Drinks consumption and staff hours from the manager, labelled |
| Recipes or prices | Lines blocked and named; offer `DRŽENO` |
| `labour_rate` | Hours shown, no total; offer `DRŽENO` |
| Artifact tool | State in `venue-setup.md` and `poptavky/` |

## Chain position

**This is Chain 1 itself.** Contracts: **event-intake-form**,
**venue-dataset**, **recipe-cost**.

## Reference files

- `../event-inquiry-intake/SKILL.md`: Steps 1 to 4, and every guest answer
- `../data-consolidate/SKILL.md`: Step 5
- `../recipe-costing/SKILL.md`: Step 6, and on a menu or headcount change
- `../event-quote/SKILL.md`: Step 8, and every counter
