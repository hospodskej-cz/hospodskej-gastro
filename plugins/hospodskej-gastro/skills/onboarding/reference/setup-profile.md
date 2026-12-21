# The setup profile: layout and degradation map

Load at Step 10, and whenever a skill needs to know where a setting lives.

## Where it lives

- **Setup page**: a private artifact titled exactly **"Nastavení podniku:
  <venue>"**, holding `## Venue context` and `## Dashboards`; else
  `venue-setup.md` in the working folder. Shareable: never a rate value or a
  credential.
- **Rates**: a separate private artifact **"Sazby podniku: <venue>"** holding
  `## Venue rates`; else `venue-rates.local.md`. This is the "confirmed in the
  venue setup" route of `../../../shared/secrets-and-rates.md`, kept apart so the
  setup page can be shared. Never copied between venues.
- **One venue per page.** The Hospodskej connector reads one venue, so a second
  venue needs its own page and its own connection.
- **Other skills' sections on the same page** (for example invoice-intake's
  supplier item pairings) are never rewritten by onboarding.

**Headings are matched exactly.** H2 anchors are English; H3 sections are Czech
because the manager reads and corrects the page.

## The block

```
## Venue context
Podnik: Bistro U Lípy (venue_id: bistro-u-lipy)
Verze profilu: 1 · Nastaveno: 2026-12-20 · Schválil: <jméno, na které jsme se zeptali>

### Systémy
| Oblast | Systém | Stav | Ověřeno |
| Pokladna | Dotykačka | přes Hospodskej | get_revenue má data za 19. 12. |
| Účetnictví | Pohoda u externí účetní | export | měsíční XML, zatím nepřišel |
| Platební terminál | ČSOB | ručně, ne pravidelně | výpis z portálu |
| Rezervace | papírový sešit | nepoužívá systém | |
| Hospodskej konektor | | živě | get_restaurant_info 2026-12-20 |

### Provozní den a otevírací doba
Hranice provozního dne: 04:00 Europe/Prague (zeptáno přímo, 2026-12-20)
day_transition_hour v Hospodském: 4, shodné (ověřeno v aplikaci)
Otevírací doba: po-čt 11:00-23:00 · pá-so 11:00-01:30 · ne zavřeno · zahrádka V-IX do 22:00
Uzávěrky: 1 denně, kasa bar; terminály T1, T2
Platby: hotovost, karta, stravenkové karty, poukazy · Spropitné: karta přes terminál, hotovost v kase
Kontrola hodin: účet 4512, export 23:41, Hospodskej 23:41, rozdíl 0 min (2026-12-20)

### Exporty
| Soubor (vzor) | Co je | Potvrzeno | Kadence | Okno |
| dotykacka_uctenky_*.csv | řádky účtenek | ano, 2026-12-20 | denně 04:30 | 1 provozní den |

### Stanoviště a vybavení
| Stanoviště | Zařízení | Výrobce, model | Servis (firma, role) |
| Bar | kávovar | neznámo | servisní firma, dispečink |
Výčep: 4 pípy, čištění vedení 1× týdně, výtěžnost sudu: neměřeno
Bezpečnost: plynový uzávěr v chodbě za kuchyní, hlavní jistič v zázemí

### Dodavatelé
| Dodavatel | IČO | Dodací dny | Uzávěrka objednávky | Kanál | Kontakt (role) | Zálohy |
| Pivovar (název z faktury) | 12345678 | út, pá | den předem 12:00 | e-mail | obchodní zástupce | sudy, přepravky |

### Bezpečnost potravin
HACCP plán: PDF ve wiki Hospodského, verze 3 z 2026-03-01, udržuje provozní
Sanitační řád: papír v kuchyni, bez data · Alergeny: tabulka u výdeje
Limity z plánu: chladnička ≤ 5 °C (HACCP v3, kap. 4)

### Lístek
Sekce: polévky, hlavní jídla, dezerty, pivo, víno, nealko, káva · Poslední změna: 2026-12-01

### Šablony
Nabídka akce: nabidka-vzor.docx (struktura odvozena 2026-12-20) · Objednávka: chybí

### Akce a kapacita
| Prostor | Sezení | Stání | Spojitelné | Pozn. |
| Salonek | 24 | 35 | s lokálem | |
Kuchyň na raut: neznámo
Podmínky pro hosty: záloha 30 %, storno do 7 dnů zdarma, dortovné, korkovné: neuvedeno

### DPH
Sazby: z nastavení produktů v pokladně; plugin je nedrží

### Sazby
| Sazba | Stav | Potvrdil | Datum |
| GASTRO_LABOUR_RATE | potvrzeno | <jméno> | 2026-12-20 |
| GASTRO_OUTAGE_COST_PER_HOUR | nenastaveno | | |

### Schválená párování
| Pravidlo | Zdroj A | Zdroj B | Třída | Stav | Schválil | Datum |

### Mezery
(generated from the map below at Step 10)

## Dashboards
Provozní přehled: <url> · Registr incidentů: <url>
```

`## Venue rates` is a table `Proměnná | Hodnota | Stav | Potvrdil | Datum`, the
only place a confirmed value is written. Stav: `v prostředí` (value not stored),
`potvrzeno`, `odhad` (labelled placeholder), `nenastaveno`.

**Every value carries its origin**: `zeptáno přímo`, `z <soubor>, potvrzeno`,
`z get_restaurant_info, potvrzeno`, or `neznámo`. States in `### Systémy`:
`živě`, `přes Hospodskej`, `vlastní konektor`, `export`, `ručně, ne
pravidelně`, `nepoužívá systém`, `neznámo`.

## Degradation map

The gaps list is generated from this table. **Missing always means "state the
limit, never guess".** Name every skill a row lists.

| Config item | Consumed by | Behaviour when missing |
|---|---|---|
| Hospodskej connector | every skill | File route; each source named file-sourced |
| Line-level POS source | `data-consolidate`, `stock-variance`, `menu-engineering`, `daily-closing`, `morning-venue-pulse` | Products without a recipe cannot be found; menu mix not estimated; the closing checks POS totals only |
| Card terminal statement | `daily-closing`, `data-consolidate` | Card line *neověřeno terminálem* |
| Business-day boundary | `data-consolidate`, `daily-closing`, `morning-report`, `stock-variance`, `root-cause`, `morning-venue-pulse` | After-midnight sales listed as ambiguous, assigned to no day; no morning run time recommended |
| Opening hours | `data-consolidate`, `morning-report`, `equipment-breakdown`, `event-inquiry-intake` | No outside-hours check; outages not priced against service hours; event dates not checked against opening |
| Clock check | `data-consolidate`, `daily-closing`, `root-cause` | Cross-source times *neověřeno*; no minute-level correlation |
| Export inventory | `data-consolidate`, `morning-venue-pulse` | Files confirmed one at a time every run; no unattended pulse on manual files |
| Stations, equipment, safety locations | `equipment-breakdown`, `incident-writeup`, `morning-report` | Diagnosis without make, model or history; no shut-off location stated, the manager is asked |
| Measured keg yield | `stock-variance`, `recipe-costing` | No yield allowance, said; none invented |
| Supplier IČO | `data-consolidate`, `invoice-intake`, `supplier-sourcing` | Suppliers join by name only as a proposal |
| Delivery days, cut-off | `reorder` | Drafts carry no delivery date; cut-off unknown, said |
| Order template | `reorder`, `supplier-sourcing` | Neutral structure, *není vaše šablona* |
| HACCP plan, SOPs, versions | `incident-writeup`, `root-cause`, `equipment-breakdown` | `requirement_not_located`, asked; no limit from memory |
| Menu sections, last change | `menu-engineering` | Sections from the POS categories, said; no before/after split by menu change |
| Event template | `event-quote`, `event-inquiry-to-quote` | Neutral structure, *není vaše šablona* |
| Spaces, capacity, guest terms | `event-inquiry-intake`, `event-quote` | No capacity check, take or decline provisional; offers carry no deposit or cancellation terms, marked to fill |
| VAT source | `recipe-costing`, `event-quote`, `menu-engineering` | Prices without VAT, *sazba DPH neuvedena* |
| Commercial rates | `event-quote`, `morning-report`, `menu-engineering`, `recipe-costing`, `equipment-breakdown`, `event-inquiry-intake` | Per `secrets-and-rates.md`: the line is blocked or a labelled internal placeholder; the gap names the rate, never a value |
| Approved pairings | `data-consolidate`, `stock-variance`, `morning-venue-pulse` | Rules proposed again; affected figures provisional |
| Connector options reviewed | systems named in Step 1 | Stay on files; *možnosti napojení neprobrány* |
| Second venue | every skill | Single venue assumed; asks before applying a value to another |

## Reconfigure

**Show current against proposed, change only what was confirmed, never wipe an
unrelated section.** New hours touch `### Provozní den a otevírací doba` only; a
new supplier or an approved pairing adds one row. `Verze profilu` changes only
with this layout; `Nastaveno` updates on every write.
