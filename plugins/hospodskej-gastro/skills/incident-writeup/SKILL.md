---
name: incident-writeup
description: "Writes up a food-safety or quality incident in a restaurant, café or bar: what was found exactly as reported (time with zone, who reported it, the measured temperature and with which thermometer), the rule it breaks cited from the venue's own HACCP plan, SOP or wiki article at the version in force, which portions and batches are suspect and where every one of them is across five places, and the containment for each. Searches history at the moment of writing and says whether the earlier fix held. Never invents a rule: one it cannot locate blocks the write-up as requirement_not_located. Drafts what a guest, the supplier or the authority may need to be told and sends nothing, never names a staff member as at fault, and keeps the venue's Registr incidentů current. Use when someone says \"zapiš incident\", \"host si stěžuje\", \"host našel v jídle sklo\", \"lednice měla ráno 9 °C\", \"vrátili jsme dodávku\", \"uzavři incident 2026-0042\", \"write up this incident\", \"a guest got sick after dinner\"."
compatibility: "Requires none. With the Hospodskej connector live it reads search_wiki and get_wiki_article (HACCP plan and SOPs in the wiki), list_invoices, get_invoice and list_suppliers (deliveries), list_prep_tasks, list_expiring_stock, list_stock_movements and analyze_write_offs (batches, expiry, write-off notes), get_recipe (allergens 1-14), list_tasks and get_task (problems staff reported) and get_revenue (what was sold). Hospodskej keeps no temperature log or HACCP record, so readings come from the venue's own sheets, logger exports and photos. Without the connector it runs on the report, photographed sheets and labels, delivery notes, a POS export and the HACCP plan as a file."
---

# Incident write-up

The record that something in the kitchen, the bar or the delivery chain did
not meet the venue's own rule. A guest finds blue plastic in the goulash. A
guest who said "bez ořechů" reacts after dessert. The cold room reads 9 °C at
opening. The chicken arrived warm and was signed for anyway. A tub of sauce
three days past its label is on the line. The DDD firm's protocol notes
droppings behind the dishwasher.

Without a write-up the plate goes back to the kitchen and the story stops
there; the rest of the batch goes to the next table. The reading is
remembered as "asi 9", with no time, no thermometer, no idea whether it was
air or meat. Weeks later the same supplier delivers warm again, and nobody
remembers that the fix agreed the first time was never done.

The skill answers five questions in order, each resting on the one before:
what was found, against which rule, how much is suspect, where all of it is
now, and whether it happened before and the last fix held. **Safety comes
before the record.**

**Quick start**

→ Safety line first when anyone or any food is at risk now
→ Find the venue setup; check for an existing register row
→ Capture what was found as stated: time with zone, reporter, reading with its thermometer
→ Cite the venue's rule at the version in force; not found → blocked, `requirement_not_located`
→ Scope outward from the suspected mechanism; gaps in traceability widen it
→ All five places, guest side first; `checked: false` is not 0; containment per place
→ Search history now; say whether the earlier fix held
→ Draft guest, supplier, authority notices; send none
→ Show the write-up; on a yes, write the register row
→ "Uzavři incident 2026-0042" is the user's call; ask who closes it

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, "Venue
setup"): where the HACCP plan lives, the incident template, stations,
suppliers, who is responsible for food safety, and the register URL under
`## Dashboards`.

| Input | Source | Form |
|---|---|---|
| The report | The person in chat, a guest e-mail, a review, a staff note | Conversation, text, screenshot |
| Readings | The venue's temperature sheet, a logger export, a probe reading, a display photo | Photo, CSV/XLSX, stated |
| The rule | HACCP plan, SOP, sanitační řád; wiki via `search_wiki`, `get_wiki_article` | PDF/DOCX, wiki |
| Deliveries | `list_invoices`, `get_invoice`, `list_suppliers`; the delivery note | Connector, photo |
| Batches, prep, expiry | `list_prep_tasks`, `list_expiring_stock`, `list_stock_movements`, labels | Connector, photo |
| Allergens | `get_recipe` (codes 1-14 from ingredients) | Connector, menu |
| Sold in the window | `get_revenue`, or a POS bill export | Connector, CSV |
| Prior incidents | The register, the venue's book, `list_tasks` (include done), `get_task`, write-off notes | Page, files, connector |

**What Hospodskej does not hold.** No temperature log: a done checklist task
"Změřit teploty v lednicích" proves a tick, not a reading. Its cases and
Google reviews are not in the connector: ask for them pasted or exported, and
say they were not searched otherwise.

## Workflow

### Step 1 — Safety line, then the report as stated

**If a guest, staff or food may be at risk right now, the instruction comes
first.** A manager filling in a form while a guest's lips swell has been
failed by the form: *"Má-li host potíže s dýcháním, otok rtů nebo jazyka nebo
kolabuje, volejte 155 a řiďte se pokyny dispečera. Zápis počká."* For a cold
room: *"Z boxu zatím nic nevydávejte, dveře držte zavřené, zboží přesuňte do
funkční lednice a zapište čas přesunu."*

Then capture **what was found as stated**. The time with its zone
(`Europe/Prague`), keeping the words (*"kolem půl desáté"*) beside the time
used. Who reported it, as a role. The reading with **which instrument**
(probe, fridge display, logger, infrared gun), **where** (core, air,
surface) and when that thermometer was last checked. A display shows air,
perhaps mid-defrost; an infrared gun shows the pack's surface. Both are kept
and labelled, never upgraded to a core temperature. A smell or a look is
captured as subjective.

### Step 2 — Cite the rule

**Every incident is against a stated rule of the venue, cited to the
document, the place in it and the version in force on the day.** The limit
for a cold room or a delivery is the venue's number from its plan, never one
from memory: plans differ, and the plan is what the inspector audits.

Search the setup's HACCP plan, then `search_wiki` ("HACCP", "příjem",
"teploty", "alergeny", the item), then SOP files. A regulation is cited only
from a document read in this session. **Cannot locate it →
`requirement_not_located`, status `blocked`, with what was searched.**
Containment and history still run; approval waits for the rule. *"Blokace je
normální výsledek: lepší otázka než vymyšlený limit."* Load
`reference/requirement-citation.md`.

### Step 3 — Scope the suspect quantity

**Reason from the suspected mechanism outward, and state the assumption.** A
hair on one plate is one portion; plastic from a cracked GN lid is every
portion from that container; a warm delivery is every pack on the delivery
note; a cold room above limit is everything inside since the last good
reading. **Incomplete traceability widens the scope** and says why; a number
that is only what could be counted prints as "nejméně". Load
`reference/scope-and-containment.md`.

### Step 4 — Five places, and containment for each

**All five places, including with zero, guest side first**: served to
guests, in service now, in prep or storage, at or returned to the supplier,
discarded. An omitted place reads "nothing there" when it means "nobody
looked". The table cell comes from `checked`: *"0 (zkontrolováno)"* or
*"nezkontrolováno"*, never one for the other.

Containment holds food, not people; owners are roles for the manager to
assign. A change in Hospodskej is handed over exactly: *"V aplikaci zapište odpis položky Kuřecí prsa, 4,2 kg, s poznámkou
„incident 2026-0042"."* Keep a labelled sample and photos before anything is
thrown away.

### Step 5 — Search history now

**The search runs when the incident is written**, because this is the only
moment anyone is looking. Search the register and the venue's book,
`list_tasks` with done items, write-off and movement notes (*"teplé",
"zkažené"*), the same supplier's invoices, and pasted complaints. Match on
type, item, supplier, station and storage unit; record each query with its
window and count.

**Say whether the earlier fix held**, the most valuable line here: *"Stejný
dodavatel dodal teplé kuře už 11. 12. (incident 2026-0031). Tehdy dohodnuté
„měřit při příjmu, nad limit nepřevzít" dnes neproběhlo: opatření
nedrželo."* No searchable source is `no_searchable_history`, never a first
occurrence; earlier incidents with no recorded fix are
`recurrence_fix_unknown`.

### Step 6 — Draft the notifications

Assess guest, supplier and authority separately; draft what is needed or
worth considering; send none. For an authority (the regional hygiene station,
KHS) the draft says the owner decides and should check the legal duty. Load
`reference/notifications.md`.

### Step 7 — Show it, then write the register row

Print the write-up in full. **The turn that shows the draft does not write
the register**; it ends with *"Mám incident zapsat do Registru incidentů jako
čekající na schválení?"* On a yes, per `../../shared/command-center.md`:
find **"<Venue>: Registr incidentů"** (setup `## Dashboards`, then exact
title, else create it private); read the row keyed
`<venue_id>_<incident_ref>` and carry forward what `root-cause` wrote; write
it per `../../shared/contracts/incident-register-record.md` with no guest
names, contacts, health details or staff names; publish. Say *"Aktualizováno
**<Venue>: Registr incidentů**, <url>. Soukromé, dokud ho nesdílíte."* only
when a URL came back; else save `registr-incidentu-<venue_id>.html` and say
*"Registr incidentů nebyl aktualizován: <důvod>."*

### Closing an incident

**Closing is the user's decision.** On *"uzavři incident 2026-0042"*: read
the row, ask *"Koho mám uvést jako toho, kdo incident uzavřel?"*, and if the
effectiveness check is empty say once *"Uzavíráte bez ověření účinnosti;
zapíšu to tak."* without blocking. Set `closed` with `closed_at`, `closed_by`,
republish. A failed write is *"Incident 2026-0042 nebyl v registru uzavřen:
<důvod>."*; an incident with no row is not in the register and is not closed.

## Approval gates

Per `../../shared/approval-gates.md`:

- **The incident is final only when the responsible person approves** the
  finding, the rule, the scope and the containment. Ask *"Kdo incident
  schvaluje?"*; never take the name from the account. Until then
  `root-cause` drafts no corrective-action plan, guest reply or supplier
  flag (gate 1 of Chains 2 and 5).
- **Nothing leaves the venue**: guest reply, reklamace and authority notice
  are drafts a person sends.
- **No write in Hospodskej**: write-offs and wiki updates are handed over.
- **Nothing blocks staff**: no containment step stops a shift or a closing.

## Output

Per `../../shared/replies.md`: safety lines; the freshness line (*"Teplotní
list do 18. 12. 22:00, faktury do 17. 12.; teplotní záznamy v Hospodskej
nejsou."*); **the write-up in full** in the venue's template when given
(never house-styled), saved as `incident-2026-0042.docx`; the five-row
containment table sorted by urgency; the history line; each notification in
an outbound block (`=== ODPOVĚĎ HOSTOVI — K ODESLÁNÍ ===` … `=== KONEC ===`),
re-read alone and rejected if it holds a staff name, a cost or another
guest's details; a figures block for every count
(`../../shared/computed-figures.md`); the record saved as
`report-output/records/incident/<venue_id>_<incident_ref>.yaml`
(`../../shared/contracts/incident.md`), summarised, never pasted; decisions
waiting.

## Edge cases and failure modes

- **A Google review three days later.** `detected_at` is when it was read;
  the portions are gone, so `served_to_guests` carries the case. A public
  reply is a draft; posting is the user's.
- **"Alergeny nezadány"** on an ingredient in `get_recipe`: the dish cannot
  be called free of the allergen, and the gap is a finding. Cross-contact
  (shared fryer oil, tongs, a board) is scoped even when the recipe is clean.
- **One guest ill an hour after lunch.** Record what was eaten, when, the
  symptoms as told; no diagnosis. Several unrelated tables reporting the same
  dish is a different signal, said plainly.
- **A thermometer never checked.** The reading stands, labelled; the
  unchecked thermometer is a finding of its own.
- **"Honza zapomněl změřit."** Recorded as the step that did not happen
  (*"příjem proběhl bez měření"*), without the name.
- **Expired stock.** Hospodskej's batch expiry is a shelf-life setting and
  `list_expiring_stock` drops batches already swept to expired; the label is
  the evidence, with "spotřebujte do" or "minimální trvanlivost do" verbatim.
- **Asked to drop the earlier incident or soften the finding.** Refused, and
  the request is noted in the record.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Runs on the report, photos, delivery notes and files; says *"Hospodskej konektor v této relaci není"* once |
| HACCP plan or SOP | `requirement_not_located`, blocked, with what was searched |
| Temperature records | The reported reading is the only measurement; no trend can be shown, and that is said |
| POS sales for the window | `served_to_guests` stays `checked: false`; asks for the bills |
| Every history source | `no_searchable_history`, never "first occurrence" |
| Venue template | Neutral structure covering the five questions; says so |
| Artifact tools | Write-up unaffected; register saved as a file with "Registr incidentů nebyl aktualizován" |

## Chain position

**Chain 2, incident-to-corrective-action**, step 1, handing
`../../shared/contracts/incident.md` to `root-cause`. **Chain 5,
incident-to-alternate-supplier**, step 1; `detected_at` opens its
three-stamp window. Writes the incident's row in the Registr incidentů.

## Reference files

| File | Load when |
|---|---|
| `reference/requirement-citation.md` | Step 2, always |
| `reference/scope-and-containment.md` | Steps 3 and 4 |
| `reference/notifications.md` | Step 6, and whenever a guest, supplier or authority is mentioned |
| `../../shared/contracts/incident.md` | On emit |
| `../../shared/contracts/incident-register-record.md` | Step 7 and on a close |
| `../../shared/command-center.md` | Step 7: when "Aktualizováno" may be said |
| `../../shared/absent-is-not-zero.md` | Steps 4 and 5 |
| `../../shared/approval-gates.md` | Before asking for any yes |
