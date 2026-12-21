# The request and its mandated response format

Steps 2 and 4 of `supplier-sourcing`. **The format is the highest-leverage
line in the request.** Without it three suppliers reply in three shapes and
the buyer converts cartons to kilos by hand, at which point the comparison is
partly the buyer's own reconstruction.

## What the request contains

1. The venue and what it is: *"bistro, 60 míst, polední menu a večerní
   lístek"*. No turnover, no margins.
2. The items, each with its spec as bought and the **base unit** to price in
   (kg, l, ks).
3. The volume per item per week, from real history with its window, or
   *"objem zatím neznáme"*. **Never inflated** to get a better price.
4. Delivery needs: days that suit, a time window, the address, access notes
   (*"zásobování ze dvora, bez rampy"*).
5. Quality needs from the venue's own HACCP plan or SOP: delivery
   temperature, shelf life at delivery. Certificates only when the venue sells
   on them.
6. The response format below, and **the reply date**.
7. Who to reply to (the buyer, from setup).

Never in the request: what the venue pays today, any invoice figure, a target
price, the name of any other supplier asked or used, food cost, margins,
internal notes, the reason for a quality-triggered search beyond what the
buyer approves saying.

## The format block (inserted into every request)

```
Prosíme o nabídku v tomto tvaru, ať můžeme nabídky porovnat:

Za každou položku:
- nabízený produkt (název, výrobce nebo značka, původ)
- velikost balení a jednotka (např. vak cca 4 kg = uveďte rozsah, karton 6 × 1 l)
- cena za balení
- cena za základní jednotku (kg / l / ks)
- u obou cen uveďte, zda jsou bez DPH, nebo s DPH, a sazbu DPH
- minimální odběr položky

Pro celou nabídku:
- dny rozvozu k nám a do kolika hodin je nutné objednat (uzávěrka)
- dodací lhůta od objednávky
- cena dopravy za jedno dodání a hranice dopravy zdarma
- minimální hodnota objednávky
- splatnost faktur
- platnost nabídky (do data)
- zálohy na obaly: které obaly, kolik za kus, jak se vracejí
- teplota při dodání a minimální trvanlivost při dodání (u chlazeného a mraženého zboží)
- certifikáty, pokud je uvádíte (BIO: číslo certifikátu a kontrolní organizace; původ)
- jak řešíte náhrady za nedostupné zboží
- IČO

Pokud některý údaj nemůžete uvést, napište to u něj, prosím.
Odpověď prosíme do <datum>.
```

The last-but-one line matters: a supplier who writes *"doprava dle dohody"*
has answered; a supplier who skipped the line has not. The two are recorded
differently.

## Conformance

An offer is **conforming** when every line of the block is answered for every
item, either with a value or with an explicit "cannot state". Otherwise it is
**non-conforming**, and every unanswered field is listed by name in
`fields_missing` (`../../../shared/contracts/supplier-bid.md`).

| The supplier wrote | Recorded as |
|---|---|
| *"2 990 Kč karton 6 kg"* | pack price 2 990, pack 6 kg; price per kg missing, a derived 498,33 labelled derived; VAT basis missing |
| *"cena 520 Kč/kg"* with no basis | price per kg 520, `basis: not_stated`; VAT basis missing |
| *"doprava zdarma"* | delivery fee 0, verbatim quoted |
| nothing about delivery | delivery fee and threshold missing |
| *"rozvoz 2× týdně"* | delivery days missing (which days?), verbatim kept |
| *"BIO"* with no number | certificate claimed, number and issuer missing |
| *"ceny platí do odvolání"* | validity missing (no date), verbatim kept |
| *"vratné přepravky"* with no amount | deposit terms incomplete: amount missing |

## Sending a non-conforming offer back

**A non-conforming offer is not compared until the gaps are filled, or until
the buyer decides to compare it as it is, labelled.** The restatement draft
thanks the supplier, lists exactly the missing fields in the supplier's own
terms, and repeats the reply date. It never mentions other offers or prices.

```
=== DOPLNĚNÍ NABÍDKY — K ODESLÁNÍ — Kávový dům Morava ===
Dobrý den, děkujeme za nabídku. Abychom ji mohli porovnat, prosíme ještě o:
- cenu za kg a zda jsou ceny bez DPH, nebo s DPH
- dny rozvozu k nám a uzávěrku objednávek
- cenu dopravy a hranici dopravy zdarma
- splatnost a platnost nabídky (do data)
- zálohy na obaly, pokud nějaké jsou
- číslo BIO certifikátu a kontrolní organizaci
Odpověď prosíme do 30. 12. 2026. Bistro U Lípy
=== KONEC ===
```

The buyer sends it. The bid record gets `restatement_drafted_at` now and
`restatement_sent_at` only when the buyer says they sent it.
