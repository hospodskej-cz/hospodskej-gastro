# The request and its mandated response format

Steps 2 and 4 of `supplier-sourcing`. **The format is what makes offers
comparable.**

## What the request contains

1. The venue and what it is: *"bistro, 60 míst, polední menu a večerní
   lístek"*. No turnover, no margins.
2. The items, each with its spec as bought and the **base unit** to price in
   (kg, l, ks).
3. The volume per item per week, from real history with its window, or
   *"objem zatím neznáme"*.
4. Delivery needs: days that suit, a time window (*"do 10:00, kuchyně otvírá v
   11:00"*), the address, access notes (*"zásobování ze dvora, bez rampy"*).
5. Quality needs from the venue's own HACCP plan or SOP, never from memory:
   delivery temperature, shelf life at delivery. BIO or origin certificates only
   when the venue sells on them.
6. The response format below, **the reply date** and who to reply to (the buyer,
   from setup).

What must never be in it is the outbound check in `supplier-loop.md`.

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

## Conformance

An offer is **conforming** when every line of the block is answered for every
item, with a value or an explicit "cannot state" (*"doprava dle dohody"* is an
answer, a skipped line is not). Otherwise it is **non-conforming**, and every
unanswered field is listed by name in `fields_missing`
(`../../../shared/contracts/supplier-bid.md`).

| The supplier wrote | Recorded as |
|---|---|
| *"2 990 Kč karton 6 kg"* | pack price 2 990, pack 6 kg; price per kg missing, a derived 498,33 labelled derived; VAT basis missing |
| *"rozvoz 2× týdně"*, *"ceny platí do odvolání"* | delivery days missing (which days?), validity missing (no date); verbatim kept |
| *"vratné přepravky"* with no amount | deposit terms incomplete: amount missing |

## Sending a non-conforming offer back

**A non-conforming offer is not compared until the gaps are filled, or until
the buyer decides to compare it as it is, labelled.** The restatement draft
lists exactly the missing fields in the supplier's own terms and repeats the
reply date. It never mentions other offers or prices.

```
=== DOPLNĚNÍ NABÍDKY — K ODESLÁNÍ — Kávový dům Morava ===
Dobrý den, děkujeme za nabídku. Abychom ji mohli porovnat, prosíme ještě o:
- cenu za kg a zda jsou ceny bez DPH, nebo s DPH
- dny rozvozu k nám a uzávěrku objednávek
- číslo BIO certifikátu a kontrolní organizaci
Odpověď prosíme do 30. 12. 2026. Bistro U Lípy
=== KONEC ===
```
