# Candidate chains and the corrective-action plan

## Part 1: ranked chains, never a verdict

**A confident wrong cause is worse than a ranked list**, because it ends the
looking. The fix goes in against the wrong mechanism, the problem returns,
and it returns as a recurrence after a "solved" incident.

### Each candidate is a chain

Not "dodavatel" or "lednice", but a sequence where every link can be checked:

> **Kandidát 1: dodávka přijela teplá**
> `chladicí řetězec u dodavatele přerušen` → `kuře přijelo nad +4 °C` →
> `na příjmu se neměřilo` → `převzato a uloženo`
>
> **Odkaz 1, pro:** 3 ze 3 balení 9,4 °C v jádře 38 min po převzetí, ostatní
> zboží v boxu 3,6 °C (foto IMG_2231, IMG_2233). **Proti:** nic přímého; řidič
> teplotu v autě nedoložil.
> **Odkaz 3, pro:** příjemka bez zapsané teploty (list Příjem 18. 12.).
> **Proti:** žádné.
> **Slabé místo:** odkaz 1 nemá přímý důkaz z auta.
> **Potvrdí:** záznam teploty z auta dodavatele za 18. 12.
> **Vyvrátí:** záznam z auta ukazující do +4 °C po celou trasu.

Every link has its own **Pro** and **Proti**, each citing the record it came
from. A link with nothing under Pro is named the weak point, in those words.

### Ranking and the tests

Rank by evidential strength. Every candidate has a **Potvrdí** (confirm) and
a **Vyvrátí** (kill) test on separate lines. After the list, one required
line:

*"Nejlevnější rozlišující test: změřit dnešní závoz od stejného dodavatele
při převzetí, vpichem, do 5 minut. Odliší kandidáta 1 (teplé z auta) od
kandidáta 2 (ohřátí u nás)."*

That line turns a ranked list into tomorrow morning's plan.

**A tie is a finding.** Where two candidates are equally supported, present
both, say the evidence cannot separate them, and name the test that would.
Never break a tie to make the answer look cleaner; a tie involving the
supplier also holds the supplier-caused flag.

### Symptom or cause

Keep asking until the answer is something a change could prevent:

| Symptom (who to talk to) | Cause underneath (what to change) |
|---|---|
| "Kuchař nezměřil kuře při příjmu" | Receiving falls at 10:00 when one person runs the kitchen, and nothing prompts the measurement |
| "Servírka zapomněla na alergii" | The allergen note travels by voice; the ticket has no allergen field the kitchen sees |
| "Omáčka byla prošlá" | Prepped tubs carry no date label, so first-in-first-out depends on memory |
| "Lednice nechladila" | Condenser never on the cleaning plan; it clogged with grease from the fryer next to it |
| "Kus plastu v jídle" | Cracked GN lids stay in use because nobody owns checking them |

The left column ends on a person and changes nothing. The right column is
what corrective action needs.

## Part 2: the corrective-action plan

One table, every row filled or deliberately empty:

| Krok | Co | Jaký odkaz řetězce ruší | Kdo (role) | Ověřit do | Ověření účinnosti |
|---|---|---|---|---|---|
| Zadržení (hotovo) | 10 kg odděleno, označeno (incident) | (zadržení, nic neruší) | šéfkuchař | splněno 18. 12. 10:55 | (nevyplňuje se) |
| Náprava | Reklamace a odvoz dodávky | (náprava tohoto případu) | provozní | 19. 12. | (nevyplňuje se) |
| Nápravné opatření 1 | Úkol „Změřit teplotu při příjmu" v checklistu Příjem, připomínka na kiosku při závozu | odkaz 3: na příjmu se neměřilo | provozní | 27. 12. | |
| Nápravné opatření 2 | Požadovat od dodavatele záznam teploty z auta ke každé dodávce | odkaz 1: řetězec u dodavatele | provozní | 27. 12. | |

- **Containment** comes from the incident, as done.
- **Correction** puts this occurrence right (discard, return, re-check the
  thermometer, repair the seal).
- **Corrective action** removes a cause, and **names the link it breaks**.
  An action that breaks no link is written outside the table as *"zlepšení,
  ne nápravné opatření"*, so it cannot pass for a fix.
- **Owner is a role**, never a name the skill picked; the manager assigns
  the person.
- **Verification date** is when someone looks at whether the action is in
  place and working.
- **The effectiveness check stays empty on purpose.** It is filled only with
  what was actually observed, by whom (role) and when (*"27. 12.: 4 závozy,
  všechny změřeny, 2,8 až 3,9 °C"*). A pre-filled check is a false record.

### When the earlier fix failed

Where the incident says `recurrence_prior_fix_failed`, the plan has a row
that says **why the earlier fix did not hold**: was it never implemented,
implemented and dropped, or aimed at a symptom? Proposing the same action
again is the most predictable way to be back here next month.

### Actions that do not block staff

Hospodskej's rule applies to every action (`../../../shared/approval-gates.md`):

| Blocking proposal (never) | Non-blocking version (propose this) |
|---|---|
| Nobody may clock in until the temperature sheet is signed | A checklist task with a reminder at opening, and the manager checks the sheet weekly |
| The kiosk stops the closing until the cleaning list is ticked | The closing goes through; unticked items go to the manager's end-of-day report |
| A cook may not receive deliveries alone | Receiving steps on the checklist, the measurement prompted, a weekly spot check |

Changes in the Hospodskej app (a checklist task, a reminder, a wiki
article for the SOP) are handed over exactly; the manager creates them.
