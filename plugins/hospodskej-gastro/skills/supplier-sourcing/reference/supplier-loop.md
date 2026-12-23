# The supplier loop: candidates, drafts, tracking

Steps 3 to 5 of `supplier-sourcing`.

## Candidates

Each candidate is listed with the source it came from:

| Source | How | Label |
|---|---|---|
| Current suppliers | `list_suppliers` and the supplier on recent invoice records for these items | `current_supplier`; the incumbent marked |
| The setup list | Suppliers recorded in setup, matched on what they sell, with the match stated (*"Kávový dům Morava, v nastavení u kávy"*) | `setup_list` |
| User-named | Suppliers the user names, with whatever contact they give | `user_named` |

- **The skill never invents a supplier, an e-mail or a phone number.** A
  missing contact is `[e-mail: neuveden]` and holds that draft.
- **Exactly one candidate** is said first: the venue depends on one supplier.
- **The incumbent** is asked to quote again only when the buyer says so; a list
  triggered by a supplier-caused flag says it is the implicated supplier. The
  complaint (reklamace) is a separate draft from `incident-writeup`, never part
  of a price request.

## One draft per supplier

**One e-mail per supplier, addressed to that supplier only**: a shared To or CC
hands each of them the competition's names. Each draft has a subject with the
venue and commodity (*"Poptávka káva - Bistro U Lípy"*) and the request
(`response-format.md`).

A draft is **DRŽENO** (`=== POPTÁVKA — DRŽENO — <dodavatel> ===`, reason on the
first line) when it has no contact address, no reply date, or the trigger flag
is not approved. Each held draft says so, even when one reason holds them all.

**Outbound check, on every draft, read alone**: reject and rewrite if it holds
any price the venue pays or any invoice figure, a target price, another
supplier's name, food cost or margins, internal notes, or a quality or
precautionary reason the buyer did not approve saying.

## The send gate

**The buyer sends.** *"Pošli to všem"* gets the drafts and one sentence:
*"Nic jsem neodeslal, pošlete je prosím ze své pošty, každému zvlášť."* A send
is recorded only when the buyer says it went, with their date; the first one is
the event's `sent_at`. A supplier added later gets its own draft, shown first.

## Tracking

| Dodavatel | Zdroj | Koncept | Odesláno (dle kupujícího) | Odpověď do | Odpověď | Dní po termínu | Stav |
|---|---|---|---|---|---|---|---|
| Kafe Brno s.r.o. | user_named | 20. 12. | 21. 12. | 23. 12. | | 6 | bez odpovědi |

- **Days past due are computed** from the reply date and today, Prague time.
- **A supplier has declined only when they wrote so**, and the record quotes it.
- **A chase** is a short draft that repeats the reply date and offers a new
  one; it says nothing about other offers, how many there are, or prices.

```
=== URGENCE — K ODESLÁNÍ — Kafe Brno s.r.o. ===
Dobrý den, 21. 12. jsme vám poslali poptávku na kávu. Pokud o nabídku
máte zájem, pošlete ji prosím do 3. 1. 2027. Děkujeme, Bistro U Lípy
=== KONEC ===
```

## Resuming

From the tracker file and the saved bid records: show the tracker with days past
due recomputed, and ask what changed (*"Přišla od Kafe Brno odpověď?"*). Never
assume a send or a reply between runs.
