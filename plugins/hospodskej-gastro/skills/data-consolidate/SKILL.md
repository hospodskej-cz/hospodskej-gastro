---
name: data-consolidate
description: "Joins one venue's POS sales lines, payments, closings, cash operations, stock items and movements, supplier invoices, recipes, write-offs, shifts and attendance into one dataset for one business-day window, per the venue-dataset contract. Checks every source's freshness and window before joining, refuses windows that do not overlap, and puts after-midnight sales on the right business day. Normalises keys up a logged ladder while keeping every original spelling, joins on product or PLU, stock item, supplier IČO, invoice number, closing and bill, and runs integrity checks in code. Classifies every key that fails to match into a named gastro class, products with no recipe among them, and proposes each fix with its count and example rows, applying nothing without a yes. Use when someone says \"dej data dohromady\", \"spoj pokladnu se skladem\", \"proč nesedí pokladna se skladem\", \"zkontroluj exporty\", \"připrav data na inventuru\", \"pull the data together\", \"consolidate the exports\" or \"why don't these numbers match\"."
compatibility: "Requires none. Reads the Hospodskej connector when live (get_revenue, list_closings, get_closing, list_cash_operations, list_cancelled_pos_bills, list_stock_items, list_stock_movements, list_stock_counts, get_stock_count, list_invoices, get_invoice, list_recipes, get_recipe, list_suppliers, list_shifts, get_employee_attendance), scoped to the files' window. The connector has no bill-line tool, so sales lines come from a POS export or a custom connector. Without the connector it runs on files alone (POS and terminal exports, invoice PDFs and ISDOC, count sheets, accounting exports), the designed path. Emits an XLSX dataset and an HTML data-quality report."
---

# Data Consolidate

The only place sources are joined and their mismatches explained. The output's
shape is fixed by `../../shared/contracts/venue-dataset.md`. **File-only is the
designed path, not the degraded one.**

**Quick start**

```
discover → freshness and window → connector pull → normalise keys → join, check
integrity → classify mismatches → reconcile in code → workbook and report
```

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, Venue setup):
the business-day boundary and opening hours, `### Exporty`, supplier IČOs, and
`### Schválená párování`. Without a setup, ask for the export folder once.

| Input | Source |
|---|---|
| Sales lines (no connector tool), payments | POS export; terminal settlement from the bank portal; custom connector |
| Every other entity | Its connector tools (`../../shared/connectors.md`), else a stock, attendance or accounting export, waste log, count sheet, recipe sheet, uzávěrka print, invoice PDF or ISDOC |

`get_revenue` is quoted as its claim; write-offs are the `waste` rows of
`list_stock_movements`.

## Workflow

### Step 1 — Discover

**Identify every file by name and header signature** (`reference/join-keys.md`),
**and say what each was identified as.** **An unrecognised file is named and set
aside**, never guessed at, never skipped silently. Three months of daily files get
a choice: latest drop or a named range, stating which was used. A locked file is
named and the rest continue.

### Step 2 — Freshness before any join

**Show each source's latest record and the business days it covers before any
figure** (`../../shared/absent-is-not-zero.md`).

*"Pokladna: účtenky do 20. 12. 01:38. Uzávěrky z Hospodského do 20. 12. 01:52.
Výpis z terminálu ČSOB jen do 19. 12. 23:59, chybí tržby po půlnoci."*

- **Windows that do not overlap are not joined at all.**
- **Partial overlap gets exactly two choices**: *(1) zúžit na společné období
  18.-19. 12., nebo (2) počkat na další export a spustit znovu.* Never narrowed
  silently; every total carries the chosen window.
- **A timestamp after the run time is a critical freshness finding**: that source
  sets no window.
- The window per entity and the business day per row: `reference/join-keys.md`.

### Step 3 — Pull connector data for the same window

**Scope every call to the window's dates**, per `../../shared/connectors.md`; an
`analyze_*` or `investigate_*` result is a lead, never a row. `list_invoices`
takes no dates: filter by issue date in code and say so. `list_stock_movements`
has a row limit: raise it; a result of exactly the limit is pulled per day; still
at the limit, flag `possibly_truncated`. **A connector and an export covering one
entity are checked for key overlap first**; on low overlap ask which is
authoritative and set the other aside by name.

### Step 4 — Normalise keys

**Apply the ladder in `reference/join-keys.md` in order, compare on the normalised
form, store the original verbatim, log every rule that fires.** Rules on
`### Schválená párování` apply automatically, and only those; **any other rule
leaves its rows unjoined** as `proposed_normalization` until a yes.

### Step 5 — Join and check integrity

**Join around the anchors in `reference/join-keys.md`.** A product reaches stock
only through its recipe, never by name likeness. **Never sum across units or VAT
bases.** Then the integrity checks, on every row, in code. **Counts 10× apart are
structural**: say so before any variance figure.

### Step 6 — Classify every mismatch

**Every unmatched record goes into one class, window first**, per
`reference/mismatch-classes.md`. **Each class comes with its fix, not just its
count**: the rule, the count, real rows before and after, and *"N řádků by se
spárovalo"*. A class with no automatic fix says so and hands the manager the exact
change and where.

### Step 7 — Count and reconcile in code

Per `../../shared/computed-figures.md`: rows in, matched, matched by an approved
rule, proposed, per class, per flag. **Reconcile before writing a word**: matched
plus proposed plus unmatched plus duplicate equals rows in, per tab.

### Step 8 — Emit

Per Output below.

## Approval gates

Per `../../shared/approval-gates.md`:

- **Propose, never apply silently.** A rule applies only on an explicit yes given
  after its count and examples were shown.
- **No yes applies a class with no automatic fix.**
- **Approved rules are saved to `### Schválená párování`** (rule, both spellings,
  class, approver, date); rejected rules too, so neither is re-proposed.
- **A pending decision leads the reply and the report** as a **ČEKÁ NA
  ROZHODNUTÍ** block per rule (`reference/mismatch-classes.md`). An approved rule
  shows **SCHVÁLENO**.
- **Nothing is written back anywhere.**

## Output

Per `../../shared/replies.md`:

- **The dataset**: `consolidate-output/venue-dataset-<venue_id>-<from>_<to>.xlsx`.
- **The data-quality report**:
  `consolidate-output/kvalita-dat-<venue_id>-<from>_<to>.html`, house style
  (`../../shared/artifact-style.md`): freshness banner; rows in against rows
  joined; the decision blocks; one block per class with count, examples and the
  fix or *"bez automatické opravy"*; integrity flags; rules applied; a lookup by
  verbatim name; the figures block. **Written for a manager**: *"12 koktejlů nemá
  recepturu, takže se ze skladu nic neodepsalo"*.
- **The reply**: decision blocks first, then the report order in `replies.md`.

## Edge cases and failure modes

- **An export with no zone** is asked about before business days are assigned.
- **Storno after payment, a return, a dobropis; a split bill**: their own
  `line_kind`, `document_kind` or payment rows; never integrity failures or
  duplicates.
- **Staff meals rung up at 100 % discount**: `line_kind: staff_meal`; a finding
  only if they are also written off and would count twice.
- **A festival stand on a second system** (NFCtron): a second sales source; event
  totals only means no lines for it, said.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Files only; every source named file-sourced |
| Files (connector only) | `sales_lines` and terminal `payments` missing, so `no_recipe` cannot be detected, said; `business_days` carries `get_revenue`'s claims |
| Terminal settlement | Card line *"neověřeno terminálem"* |
| Approved-pairings list | Every rule proposed again; affected figures provisional |
| XLSX writer | HTML report and the ≤12-row decision table only, said; never install a package |

## Chain position

- **Chain 1, event-inquiry-to-quote**: the second skill, at Step 5.
- **Chain 3, morning-venue-pulse**: step 1; unattended, so it applies only
  approved rules and lists the rest as *"čeká na schválení"*.
- Hands over **venue-dataset**.

## Reference files

| File | Load when |
|---|---|
| `reference/join-keys.md` | Before Step 1: signatures, anchors, ladder, windows, business days, integrity checks |
| `reference/mismatch-classes.md` | Step 6: the classes, fixes, the decision block |
