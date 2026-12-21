# The supplier loop: candidates, drafts, tracking

Steps 3 to 5 of `supplier-sourcing`. Between "find another supplier" and a
pile of offers: who is asked, what each one receives, and who has not
answered.

## Candidates

Three sources, each candidate listed with the one it came from:

| Source | How | Label |
|---|---|---|
| Current suppliers | Who supplies these items now: `list_suppliers`, the supplier on recent invoice records for these items | `current_supplier`; the incumbent marked |
| The setup list | Suppliers the venue recorded in setup, matched on what they sell, with the match stated (*"Kávový dům Morava, v nastavení u kávy"*) | `setup_list` |
| User-named | Suppliers the user names in the conversation, with whatever contact they give | `user_named` |

- **The skill never invents a supplier, an e-mail or a phone number.** A
  missing contact is `[e-mail: neuveden]` and holds that draft.
- **Exactly one candidate** is said plainly, first: the venue is dependent on
  one supplier for this.
- **The incumbent** is asked to quote again only when the buyer says so. When
  the trigger was a supplier-caused flag, the list says the incumbent is the
  implicated supplier and leaves the choice to the buyer. The complaint to that
  supplier (reklamace) is a separate draft from `incident-writeup`, never part
  of a price request.
- A supplier found by web search, if the session can search and the user asked,
  is *nalezeno na webu, neověřeno*, contact only as published, and a candidate
  only once the user adds it.

## One draft per supplier

**One e-mail per supplier, addressed to that supplier only.** Never one e-mail
with every candidate in To or CC: it hands each of them the competition's
names. Each draft: the addressee, a subject with the venue and commodity
(*"Poptávka káva - Bistro U Lípy"*), the request (`response-format.md`), the
reply date, who to reply to.

```
=== POPTÁVKA — K ODESLÁNÍ — Pražírna Letná ===
...
=== KONEC ===
```

A draft is **DRŽENO** (`=== POPTÁVKA — DRŽENO — <dodavatel> ===`, reason on the
first line) when it has no contact address, no reply date, or the trigger flag
is not approved. A condition that holds every draft is stated once above them;
each held draft still says it is held.

**Outbound check, on every draft, read alone**: reject and rewrite if it holds
any price the venue pays or any invoice figure, a target price, another
supplier's name, food cost or margins, internal notes, or a precautionary or
quality-trigger label the buyer did not approve saying.

## The send gate

**The buyer sends.** *"Pošli to všem"* gets the drafts and one sentence:
*"Nic jsem neodeslal, pošlete je prosím ze své pošty, každému zvlášť."* No send
tool is called, even when one exists. A send is recorded only when the buyer
says it went, with their date; the first one is the event's `sent_at`. A
supplier added later gets its own draft, shown before anything about it is
recorded.

## Tracking

The tracker lives in `poptavky/poptavka-<komodita>-<datum>.xlsx` (or is
printed and marked *neuloženo* when nothing can be saved):

| Dodavatel | Zdroj | Koncept | Odesláno (dle kupujícího) | Odpověď do | Odpověď | Dní po termínu | Stav |
|---|---|---|---|---|---|---|---|
| Pražírna Letná | user_named | 20. 12. | 20. 12. | 23. 12. | 22. 12. | | nabídka, kompletní |
| Kávový dům Morava | setup_list | 20. 12. | 20. 12. | 23. 12. | 23. 12. | | nabídka, neúplná, žádost o doplnění koncept |
| Kafe Brno s.r.o. | user_named | 20. 12. | 21. 12. | 23. 12. | | 6 | bez odpovědi |

- **Days past due are computed** from the reply date and today, Prague time.
- **Silence is "bez odpovědi", never "odmítl".** A supplier has declined only
  when they wrote so, and the record quotes it.
- **The event is never closed automatically**, by time or by silence. It stays
  open until the buyer decides or closes it, and the next run shows it.
- **A chase** is a short draft that repeats the reply date and offers a new
  one; it says nothing about other offers, how many there are, or prices.

```
=== URGENCE — K ODESLÁNÍ — Kafe Brno s.r.o. ===
Dobrý den, 21. 12. jsme vám poslali poptávku na kávu. Pokud o nabídku
máte zájem, pošlete ji prosím do 3. 1. 2027. Děkujeme, Bistro U Lípy
=== KONEC ===
```

## Resuming

A new chat resumes from the tracker file and the saved bid records: the skill
reads them, shows the tracker with days past due recomputed, and asks what
changed (*"Přišla od Kafe Brno odpověď?"*). Nothing about a send or a reply is
assumed between runs.
