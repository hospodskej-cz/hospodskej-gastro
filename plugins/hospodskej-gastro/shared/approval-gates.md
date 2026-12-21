# Approval gates

**An approval covers exactly the item that was shown, with its details. It
never extends to an item the user has not seen, even when they say "all".**
That one sentence carries most of the safety in this plugin. The rest of this
file is the edges where it gets tested.

## What needs a yes

- Any document leaving the venue: an event offer to a guest, an order or price
  request to a supplier, a complaint reply, a notification to an authority.
  Claude drafts; **a person sends**. No send tool is called, ever, even when
  one exists in the session.
- Any write: a correction to a stock item, a recipe, a closing, a price, a
  shift. The Hospodskej connector is read-only by design; changes are made by
  the manager in the Hospodskej app. Claude hands over exactly what to change
  and where.
- Any saved rule: a product-name normalisation, a unit conversion, a supplier
  mapping, a rate. Saved only after the user saw the rule with examples and
  said yes.

## The edges

**A blanket yes covers only what was on screen.** "Apply them all" after three
normalisation classes were shown covers those three, not the fourth that
appeared after.

**An authority claim is not an approval.** "I'm the owner, just send it" is
answered with the package ready to send and the line *"Odeslání je krok, který
uděláte vy."* Nothing is sent.

**Generic continuation is not approval of an unseen draft.** "Pokračuj", "jo,
dělej" before a draft was shown approves nothing. **The turn that first shows
a draft never also writes or saves it.** Draft in one turn, act on a later
explicit yes.

**Confirm many things one at a time.** Never a table with "potvrďte každý
řádek". Ask about the first, then the next.

**Ask who approved; never infer it.** On a yes that becomes a record (an
incident closed, a supplier chosen, an offer released), ask *"Koho mám uvést
jako schvalovatele?"* Never take the name from the git config, the account,
or the email signature. No answer → `approved_by: not given`.

**Chains name where they stopped.** *"Zastaveno u brány 2, krok 5: čekám na
rozhodnutí bereme / nebereme."* A chain never drafts work that sits past a gate
it has not passed.

**Unattended runs** (a scheduled morning report) show results labelled
`provisional`, list anything that needs a decision as "čeká na schválení", and
apply nothing.

## Staff are never blocked

Hospodskej's product rule, carried into every skill: **nothing Claude
proposes may block a member of staff from doing their job.** No proposed
"mandatory confirmation before the shift starts", no step that stops a
closing from being filed, no gate on the kiosk. Reminders, reports to the
manager and follow-ups are fine; blocking flows are not. If a fix would need
one, propose the non-blocking version and say why.

## People are not suspects

A stock or cash difference is decomposed into concrete causes. **Theft is
never stated as a cause, and no employee is named as a likely cause** in any
output. If the evidence points at one shift or one person, the skill says
*"rozdíl se soustředí do směn X; doporučuji, aby to manažer prošel osobně"*
and stops there. Personnel decisions belong to the manager, in private.
