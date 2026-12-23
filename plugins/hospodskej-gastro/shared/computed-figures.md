# Computed figures

**Every count, sum, ratio and "N of M" in a reply is produced by code and
printed from the result.** Reading a table and adding it up in prose is how a
food-cost percentage ends up 3 points off and nobody can say why.

## Rules

1. **Compute, then quote.** Run the arithmetic in code (a script written
   for this run, a SQL query), then copy the printed
   values into the reply. Never retype, re-round or recompute a number by
   hand after the code ran.
2. **Every run emits a figures block** before the prose is written:

   | Figure | Value | Computed from | Filter or query |
   |---|---|---|---|
   | Tržba bez DPH | 48 312,40 Kč | sales lines, 412 rows | business day 2026-12-19, terminals 1–3 |
   | Food cost % | 31,2 % | recipe cost ÷ sales | dishes with a recipe only (388 of 412 lines) |

   The prose quotes the block. A figure that is not in the block does not
   appear in the prose.
3. **Ratios come from the same computation as their parts.** If the reply says
   "food cost 31,2 % on 48 312 Kč", both numbers come from one run.
4. **Subtotals reconcile.** Parts must add up to the total they claim to
   split. If they do not, the gap is shown as its own line.
5. **Money carries currency and VAT basis.** Always say `Kč s DPH` or `Kč bez
   DPH`. Mixing them in one table is a defect.
6. **Negative claims cite the query.** "Not found by search for invoice
   2024-0815 in list_invoices, 1.–19. 12." is a fact. "There is no such
   invoice" is not.
7. **No code execution available?** Say once, plainly: *"Spočítáno čtením, ne
   výpočtem — ověřte."* and keep the figures block anyway.
8. **Connector results are inputs, not outputs.** A total returned by a
   Hospodskej tool (for example `get_revenue`) may be quoted as that tool's
   figure ("podle get_revenue"), but if the skill derives anything from it,
   the derivation is computed and shown.

## When the data is a file

The plugin ships no code. Write a short script for the run, standard library
only, read-only, and make it:

- **parse Czech numbers explicitly**: `48 312,40`, `31,2 %`, `1 200 Kč`,
  including non-breaking spaces;
- **count what it could not read** and report it as *missing or unreadable,
  excluded*, never as 0;
- **stop when a named column is not in the file** and list the columns that
  are, instead of summing nothing;
- **use decimal arithmetic for money** and take a ratio only over rows that
  have both values; a zero denominator is `chybí`, not 0 %;
- print the figures block.

When the data lives in a connector or a database, use its own aggregates.
