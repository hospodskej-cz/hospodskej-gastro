# Hospodskej Gastro

A Claude plugin for restaurants, cafés and bars, published by
[Hospodskej](https://hospodskej.cz). It reconciles the daily closing down to
concrete items, writes the morning report, explains stock variance, reads
supplier invoices into stock, drafts orders, writes up food-safety incidents
and corrective actions, diagnoses equipment breakdowns, and costs event
offers, recipes and menus. Output is in Czech.

The plugin itself, with the full skill list and a statement of everything it
runs, reads and writes, is in [`plugins/hospodskej-gastro/`](plugins/hospodskej-gastro/README.md).

## Install

From the Claude plugin directory, or in Claude Code:

```
claude plugin marketplace add hospodskej-cz/hospodskej-gastro
claude plugin install hospodskej-gastro@hospodskej
```

It works best with the Hospodskej connector (read-only, one venue at a time)
and also works from exported files when a venue has no connector.

## License and contact

Apache-2.0, see [LICENSE](LICENSE) and [NOTICE](NOTICE.md). Questions:
info@hospodskej.cz.

This repository is generated from Hospodskej's private source on each
release; pull requests here are read but not merged directly.
