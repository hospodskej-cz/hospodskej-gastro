---
name: data-consolidate
description: "Joins one venue's POS sales lines, payments, closings, cash operations, stock items and movements, supplier invoices, recipes, write-offs, shifts and attendance into one dataset for one business-day window, per the venue-dataset contract. Checks every source's freshness and window before joining, refuses windows that do not overlap, and puts after-midnight sales on the right business day. Normalises keys up a logged ladder while keeping every original spelling, joins on product or PLU, stock item, supplier IČO, invoice number, closing and bill, and runs integrity checks in code. Classifies every key that fails to match into a named gastro class, products with no recipe among them, and proposes each fix with its count and example rows, applying nothing without a yes. Use when someone says \"dej data dohromady\", \"spoj pokladnu se skladem\", \"proč nesedí pokladna se skladem\", \"zkontroluj exporty\", \"připrav data na inventuru\", \"pull the data together\", \"consolidate the exports\" or \"why don't these numbers match\"."
compatibility: "Requires none. Reads the Hospodskej connector when live (get_revenue, list_closings, get_closing, list_cash_operations, list_cancelled_pos_bills, list_stock_items, list_stock_movements, list_stock_counts, get_stock_count, list_invoices, get_invoice, list_recipes, get_recipe, list_suppliers, list_shifts, get_employee_attendance), scoped to the files' window. The connector has no bill-line tool, so sales lines come from a POS export or a custom connector. Without the connector it runs on files alone (POS and terminal exports, invoice PDFs and ISDOC, count sheets, accounting exports), the designed path. Emits an XLSX dataset and an HTML data-quality report."
---

# Data Consolidate

The foundation layer. Every reporting and costing skill reads the dataset this
skill produces instead of the raw sources, and this is the only place sources
are joined and their mismatches explained. The shape is fixed by
`../../shared/contracts/venue-dataset.md`.

**Why it exists.** A venue's data arrives as files: the POS export, the card
terminal statement from the bank portal, supplier invoices as PDF or photo, the
accountant's XML, a count sheet. The same beer is `Pilsner 0,5` in the POS,
`Plzeň 12° 0,5 l` on the recipe and `PU 12° sud 50l` on the invoice. Joined
naively, the variance lands on the bar staff when the cause was a recipe nobody
linked; an invoice scanned twice doubles the stock receipt; a terminal
statement cut at midnight invents a card difference out of Friday's late bills.

**File-only is the designed path, not the degraded one.** The Hospodskej
connector adds closings, cash operations, stock, invoices, recipes and shifts,
but it has no bill-line tool.

**Quick start**

```
→ 1  Discover files by name and header signature; set aside the unrecognised
→ 2  Freshness and window per source, shown before anything is joined
→ 3  Pull connector data scoped to the same window
→ 4  Normalise keys up the ladder; log every rule; keep every verbatim value
→ 5  Join around the anchors; integrity checks in code
→ 6  Classify every mismatch, window first; propose each fix
→ 7  Count and reconcile in code
→ 8  Emit the workbook and the report; pending decisions lead
```

## Inputs

**First, find the venue setup** (`../../shared/gastro-domain.md`, Venue setup):
the business-day boundary and opening hours, `### Exporty`, supplier IČOs, and
`### Schválená párování`. Without a setup, ask for the export folder once, state
every assumption, and suggest `onboarding` at the end.

| Input | Source | Form |
|---|---|---|
| Sales lines, storno | POS export; custom connector | CSV / XLSX (no connector tool at line level) |
| Day revenue totals | `get_revenue` | Connector, quoted as its claim |
| Payments | POS export; terminal settlement from the bank portal | CSV / XLSX / PDF |
| Closings, cash operations, voids | `list_closings`, `get_closing`, `list_cash_operations`, `list_cancelled_pos_bills`; POS uzávěrka print | Connector; PDF, photo |
| Stock items, movements, write-offs, counts | `list_stock_items`, `list_stock_movements` (write-offs are `waste`), `list_stock_counts`, `get_stock_count` | Connector; stock export, waste log, count sheet |
| Invoices and lines | `list_invoices`, `get_invoice`; PDF, ISDOC, accounting export | Connector, file |
| Recipes | `list_recipes`, `get_recipe` | Connector; recipe sheet |
| Shifts, attendance | `list_shifts`, `get_employee_attendance` | Connector; attendance export |
| Suppliers | `list_suppliers` (no IČO); IČO from invoices | Connector, file |

## Workflow

### Step 1 — Discover

**Identify every file by name and header signature, and say what each was
identified as.** `export(3).csv` is anything. Signatures are in
`reference/join-keys.md`. **An unrecognised file is named and set aside**, never
guessed at, never skipped silently. Three months of daily files get a choice:
latest drop or a named range, stating which was used. A locked file is named and
the rest continue.

### Step 2 — Freshness before any join

**Show each source's latest record and the business days it covers before
any figure.** A stale export is the normal failure, and a dataset built on it
looks like a quiet day.

*"Pokladna: účtenky do 20. 12. 01:38. Uzávěrky z Hospodského do 20. 12. 01:52.
Výpis z terminálu ČSOB jen do 19. 12. 23:59, chybí tržby po půlnoci."*

- **Windows that do not overlap are not joined at all**, rather than producing
  a dataset full of manufactured mismatches.
- **Partial overlap gets exactly two choices**: *(1) zúžit na společné období
  18.-19. 12., nebo (2) počkat na další export a spustit znovu.* Never narrowed
  silently; every total carries the chosen window.
- **A timestamp after the run time is a critical freshness finding**: that
  source sets no window; its rows carry `future_timestamp`.
- **The window applies by entity** (activity, reference, history), per
  `reference/join-keys.md`. The last inventura before the window is kept as the
  opening balance for `stock-variance`.
- **Business days, not calendar days**: rows are assigned with the setup's
  boundary or the closing's own window; without a boundary, rows in the
  ambiguous hours are flagged and assigned to no day.

### Step 3 — Pull connector data for the same window

**Scope every call to the window's dates; a wider pull manufactures window
mismatches.** Per `../../shared/connectors.md`, a tool's total is its claim and
an `analyze_*` or `investigate_*` result is a lead, never a row.
`list_invoices` takes no dates: filter by issue date in code and say so.
`list_stock_movements` has a row limit: raise it, and when a result returns
exactly the limit, pull per day; still at the limit, flag `possibly_truncated`.
**A connector and an export covering one entity are checked for key overlap
first**; low overlap means they are not two views of one system: ask which is
authoritative and set the other aside by name.

### Step 4 — Normalise keys

**Apply the ladder in order, compare on the normalised form, store the original
verbatim**: trim, case, diacritics, punctuation, size suffix (`0,5 l`, `0.5l`,
`500 ml`), leading zeros in PLU and IČO, per `reference/join-keys.md`. A size is
normalised in format, never stripped: `Pilsner 0,3` and `Pilsner 0,5` stay two
products. **Every rule that fires is logged.** Rules on `### Schválená párování`
apply automatically, and only those; **any other rule leaves its rows unjoined**
as `proposed_normalization` until a yes, so no consumer mistakes a proposal for
a join.

### Step 5 — Join and check integrity

**Join around the anchors: product or PLU, stock item, supplier by IČO, invoice
as supplier plus number, business day, closing, bill.** A product reaches stock
only through its recipe, never by name likeness. **Never sum across units or VAT
bases**: an invoice line in `karton` against a stock item in `l` with no stated
conversion is a flag, not a total.

**Integrity checks run on every row, in code**: net and gross mixed, negative
quantities that are not storno, a return or a dobropis, bills outside opening
hours, a sale before the product existed, future timestamps, a bill whose lines,
total and payments disagree. Each is a named flag, counted, shown with examples,
fixed nowhere silently. **Counts 10× apart are structural** (POS 412 beers, keg
deductions 41): say so before any variance figure.

### Step 6 — Classify every mismatch

**Every unmatched record goes into one class, window first**, per
`reference/mismatch-classes.md`: window, product name drift, product with no
recipe, stock unit with no stated conversion, supplier name drift, duplicate,
VAT basis mix, partial source, orphan. **Each class comes with its fix, not just
its count**: the rule, the count, real rows before and after, and *"N řádků by
se spárovalo"*. A class with no automatic fix says so and hands the manager the
exact change and where. Products with no recipe, the most common cause of stock
variance, get their own list sorted by quantity sold.

### Step 7 — Count and reconcile in code

**Every count comes from code**, per `../../shared/computed-figures.md`: rows
in, matched, matched by an approved rule, proposed, per class, per flag.
**Reconcile before writing a word**: matched plus proposed plus unmatched plus
duplicate equals rows in, per tab. A headline that disagrees with its own class
counts discredits every finding beside it.

### Step 8 — Emit

The workbook and the report, per Output.

## Approval gates

Per `../../shared/approval-gates.md`:

- **Propose, never apply silently.** A rule applies only on an explicit yes
  given after its count and examples were shown. *"Použij všechno"* covers the
  classes already shown; a new class is presented first.
- **No yes applies a class with no automatic fix**: duplicates, orphans and
  products with no recipe are questions.
- **Approved rules are saved to `### Schválená párování`** (rule, both
  spellings, class, approver, date); rejected rules too, so neither is
  re-proposed and scheduled runs propose nothing. The approver is asked
  (*"Koho mám uvést jako schvalovatele?"*), else `not given`.
- **A pending decision leads the reply and the report** as a bold **ČEKÁ NA
  ROZHODNUTÍ** block per rule: the pair, why, rows and quantities touched, what
  yes and no each do, the reply asked for. An approved rule shows **SCHVÁLENO**.
- **Nothing is written back anywhere.** A fix in the source (rename a POS
  product, add a recipe, merge stock items) is handed over as the exact change.

## Output

Per `../../shared/replies.md`:

- **The dataset**: `consolidate-output/venue-dataset-<venue_id>-<from>_<to>.xlsx`,
  one tab per entity plus `_sources`, `_normalizations`, `_mismatches`. A missing
  tab is listed as missing, never written empty.
- **The data-quality report**: `consolidate-output/kvalita-dat-<venue_id>-<from>_<to>.html`,
  house style (`../../shared/artifact-style.md`): freshness banner; stat tiles,
  rows in against rows joined; the decision blocks; one block per class under its
  plain Czech name with count, examples, *"N by se spárovalo"* and the fix or
  *"bez automatické opravy"*; integrity flags; rules applied; a verbatim lookup
  (search `Pilsner 0,5`, find its rows); the figures block. **Written for a
  manager**: not "no_recipe, 35 rows" but *"12 koktejlů nemá recepturu, takže se
  ze skladu nic neodepsalo"*.
- **The reply**: about 150 words, hard limit 200; decision blocks first, then
  venue, window and freshness, the headline, up to three exceptions, the files.

## Edge cases and failure modes

- **POS export in UTC, connector in Prague time**: an hour on the wrong side of
  the boundary. The setup's clock check catches it; an export with no zone is
  asked about before business days are assigned.
- **Product renamed mid-window**: both spellings kept; join by PLU if given,
  else a `name_drift` proposal.
- **Storno after payment, a return, a dobropis; a split bill**: their own
  `line_kind`, `document_kind` or payment rows; never integrity failures or
  duplicates.
- **Staff meals rung up at 100 % discount**: `line_kind: staff_meal`; a finding
  only if they are also written off and would count twice.
- **Keg and crate deposits**: `deposit` lines, never cost of goods.
- **A festival stand on a second system** (NFCtron): a second sales source;
  event totals only means no lines for it, said.
- **A deduction from the wrong stock item**: the deduction's source is the order
  line's product; report the mapping, never blame the bar.

## Degradation

| Not available | What happens |
|---|---|
| Hospodskej connector | Files only, a complete outcome; every source named file-sourced |
| Files (connector only) | `sales_lines` and terminal `payments` missing, so `no_recipe` cannot be detected, said; `business_days` carries `get_revenue`'s claims |
| Terminal settlement | Card line *"neověřeno terminálem"* |
| Business-day boundary | Ambiguous-hour rows flagged, assigned to no day, listed |
| Approved-pairings list | Every rule proposed again; affected figures provisional |
| Code execution | *"Spočítáno čtením, ne výpočtem, ověřte."* once; figures block kept |
| XLSX writer | HTML report and the ≤12-row decision table only, said; never install a package |

## Chain position

- **Chain 1, event-inquiry-to-quote**: step 2, between `event-inquiry-intake`
  and `recipe-costing`.
- **Chain 3, morning-venue-pulse**: step 1; unattended, so it applies only
  approved rules and lists the rest as *"čeká na schválení"*.
- Hands over **venue-dataset**. If the join is wrong, every consumer is wrong in
  ways that are hard to trace.

## Reference files

| File | Load when |
|---|---|
| `reference/join-keys.md` | Steps 1, 2, 4, 5: signatures, anchors, ladder, windows, business days, integrity checks |
| `reference/mismatch-classes.md` | Step 6: the classes, detection, fixes, the decision block |
| `../../shared/contracts/venue-dataset.md` | Steps 5 and 8: the output shape |
| `../../shared/absent-is-not-zero.md` | Step 2, always |
| `../../shared/computed-figures.md` | Step 7, before any figure |
| `../../shared/approval-gates.md` | Before applying or saving any rule |
| `../../shared/connectors.md` | Step 3 |
