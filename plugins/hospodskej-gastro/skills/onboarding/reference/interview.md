# The interview script

Load when running the interview. **One question per message**, in the
manager's words, with one line before each step saying what it is for. A
question a document or `get_restaurant_info` already answered becomes
*confirm or correct*, naming the source. **"Nevím, musel bych se zeptat" is a
complete answer**, always met with the same line:

*"V pořádku, dám to do seznamu toho, co chybí, a jedeme dál."*

Never push for a deferred answer, never ask the same thing twice in one
session, never offer a product name before the manager names theirs.

## Step 1: systems

Before: *"Nejdřív, s čím pracujete. Pak budu vědět, co si přečtu sám a na co se
musím zeptat."*

| Area | Question |
|---|---|
| POS | *"Na čem markujete? Jakou máte pokladnu?"* |
| Accounting | *"Kdo vám vede účetnictví a v čem, víte to?"* ("Má to účetní u sebe" is a full answer: route = the accountant's export) |
| Card terminal | *"Přes jakou banku nebo terminál vám chodí platby kartou?"* |
| Reservations | *"Berete rezervace? Kam je zapisujete?"* (a paper book is a valid answer) |
| Suppliers | *"Jak objednáváte u dodavatelů? Telefonem, mailem, přes nějaký portál?"* |
| Hospodskej | *"Používáte aplikaci Hospodskej?"* |

After the last: the connector test (SKILL.md Step 1). For each named system
with no connector, one line and nothing more: *"Pro Pohodu tu konektor není.
Zatím pojedeme z exportu, možnosti napojení probereme na konci."*

## Step 2: documents

*"Pošlete mi najednou, co máte po ruce, ať se vás nemusím ptát na věci, které už
máte sepsané. Cokoli můžete přeskočit:*
*- ceníky dodavatelů nebo poslední faktury od hlavních dodavatelů*
*- jídelní a nápojový lístek*
*- receptury nebo normy (přeskočte, jsou v Hospodském)*
*- HACCP plán, sanitační řád, přehled alergenů*
*- seznam dodavatelů*
*- jednu nabídku na akci, kterou jste opravdu posílali, a jednu objednávku dodavateli*
*Smlouvy a doklady zaměstnanců sem neposílejte."*

The skip tag is added only for what a live connector actually returned. From
the menu, the sections and the date of the last menu change are read and
confirmed (*"Lístek je z 1. 12., sedí?"*).

## Step 3: exports

*"Kam vám chodí exporty z pokladny, třeba denní přehled účtenek? Do složky, do
mailu, nebo si je stahujete sami?"* Then **one file per message**:

*"`dotykacka_uctenky_2026-12-19.csv` vypadá jako řádky účtenek: číslo účtu, čas,
produkt, množství, cena s DPH. Sedí to?"*

Then: *"Jak často tenhle soubor vzniká a za jaké období?"*

## Step 4: business day and opening hours

The questions are in `business-day-and-time.md`. The one that is never skipped:
*"Když v pátek prodáte pivo v půl druhé ráno, patří do pátku, nebo do soboty?"*

## Step 5: stations and equipment

*"Teď vybavení, abych při poruše věděl, s čím počítat. Jaká máte stanoviště?
Třeba kuchyň, bar, výdej, pizza pec, myčka."* Then per station:

- *"Co je na baru za vybavení, které když vypadne, zastaví provoz?"*
- *"Víte výrobce nebo model? Stačí, co je na štítku."*
- *"Kdo vám to opravuje? Stačí firma."*
- Bar only: *"Kolik máte píp a jak často se čistí vedení? Měřili jste někdy,
  kolik piv reálně natočíte z padesátilitrového sudu?"*
- Once: *"Kde je hlavní uzávěr plynu, vody a hlavní jistič?"* (what a breakdown
  or a gas smell needs first)

## Step 6: suppliers

*"Kteří jsou vaši hlavní dodavatelé? Klidně jen pět nejdůležitějších, zbytek
doplníme jindy."* Then per supplier, one at a time:

- *"Na faktuře od pivovaru je IČO 12345678. Beru ho jako jeho identifikaci, sedí?"*
- *"Ve které dny vám vozí, a do kdy musí být objednávka?"*
- *"Komu objednávku posíláte? Stačí role, třeba obchodní zástupce nebo dispečink."*
- *"Vozí vám zboží se zálohou, sudy, přepravky, bomby CO2?"*

And once: *"Máte nějakou objednávku, kterou jste opravdu posílali? Podle ní
udělám vzor."*

## Step 7: food safety

- *"Kde máte HACCP plán? Na papíře v kuchyni, v PDF, nebo ve wiki v Hospodském?"*
- *"Z jakého je data, nebo jaká je to verze?"*
- *"Kdo ho udržuje? Stačí role."*
- *"Máte zvlášť sanitační řád a přehled alergenů? Kde?"*

## Step 8: events

- *"Pošlete mi jednu skutečnou nabídku na akci, kterou jste posílali hostovi.
  Jméno hosta klidně začerněte."*
- *"Jaké prostory nabízíte na akce? U každého: kolik lidí na sezení a kolik na
  stání?"*
- *"Dají se prostory spojit? A platí to i v zimě, nebo jen se zahrádkou?"*
- *"Kolik jídel kuchyň zvládne vydat najednou, třeba na raut?"*
- *"Jaké podmínky dáváte hostům: zálohu, storno, minimální útratu, dortovné,
  korkovné?"* These go on offers, so they belong on the setup page, not with the
  internal rates.

## Step 9: rates

Before: *"Teď pár čísel pro kalkulace. Uložím je jen na vaši soukromou stránku se
sazbami, nikdy do nastavení, které se dá sdílet, a nikdy do nabídky pro hosta.
Kdo chce přísnější cestu, nastaví je jako proměnné prostředí."*

| Rate | Question |
|---|---|
| Labour | *"Kolik vás v průměru stojí hodina práce včetně odvodů? Stačí průměr za podnik, mzdy jednotlivců nechci."* |
| Food and beverage targets | *"Jaký food cost chcete držet? A u nápojů?"* |
| Event margin, rounding | *"S jakou marží počítáte u akcí? Je typ akce, kde je jiná? Zaokrouhlujete ceny na devítky?"* |
| Outage cost | *"Když vám v pátek večer hodinu nejede kuchyň, kolik vás to zhruba stojí na marži?"* |
| Stale inquiry | *"Po kolika dnech bez odpovědi je poptávka na akci pro vás mrtvá?"* |
| Who | *"Koho mám uvést jako toho, kdo sazby potvrdil?"* |

A variable already set in the environment is not asked: *"Hodinová sazba je
nastavená v prostředí, ta platí."*

## Step 10: the yes

*"Tohle je celé nastavení. Mám ho uložit? Odpovězte „ano“ (soukromá stránka i
soubor), nebo „ano, jen soubor“."* Nothing else in that message asks anything.

## Step 11: connector options

*"Chcete teď projít, jak by šla napojit Pohoda a terminál ČSOB, nebo později?"*
"Později" ends it.

## Reconfigure

Current against proposed, then one question:

*"Teď máte: pá-so 11:00-01:30. Nově: pá-so 11:00-02:00. Ostatní dny beze
změny. Mám to tak zapsat?"*
