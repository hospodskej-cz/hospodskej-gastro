# Artifact style

Reports and pages this plugin produces (morning report, data-quality report,
stock variance, incident register, comparison pages) share one look: **a
kitchen ticket, not a landing page.** Dense, flat, readable from a metre away
on a phone propped against the bar. It borrows the spirit of Hospodskej's own
"Pivní tácek" design (coaster cream, bottle green, ochre highlight), without
claiming to be the app.

Documents that leave the venue (an event offer, an order, a complaint reply)
**use the venue's own template** when one was given in setup, never this
house look.

## Tokens

```
--paper        #FAF6EE   coaster cream ground
--card         #FFFFFF   flat card, 1px --line border
--line         #E6DCC8   warm beige hairline (never grey)
--ink          #1F2A24   primary text
--ink-2        #4A564F   secondary text (never lighter: meta must read from a metre)
--accent       #2C4F3F   bottle green: actions, links, headings
--highlight    #E9D3A6   ochre: selection, emphasis. Ochre is never a warning.
--good         #2E7D4F   --good-soft  #E3F1E8
--warn         #B8620F   --warn-soft  #FBEBD9
--critical     #B3261E   --critical-soft #F9E1DF
--font         Manrope, "Segoe UI", system-ui, sans-serif
--mono         "JetBrains Mono", Consolas, monospace  (figures tables only)
```

Both light and dark themes, always (`prefers-color-scheme`). No gradients, no
hero banners, no shadows, no stock photos, no emoji icons.

## Components

- **Header**: venue, business day, generated-at time with zone.
- **Freshness banner** (required, first under the header): one row per
  source with its last timestamp; anything stale or missing in `--warn` /
  `--critical`.
- **Safety strip** (only when there is one): above everything, `--critical`.
- **Stat tile**: label, value with unit and VAT basis, delta vs comparison
  with the comparison named ("vs. sobota 13. 12.").
- **Status pill**: tint ground + dark text + hairline in the tone.
- **Table**: right-aligned numbers, Czech number format, a total row that
  reconciles (see computed-figures.md).
- **Breakdown bar**: a difference split into its items, with the remainder
  as its own grey segment labelled "zbytek".
- **Proposal block**: anything awaiting a yes, outlined in `--accent`, with
  the exact change and where to make it in the Hospodskej app.
- **Figures block**: collapsible, at the bottom.
- **Footer**: the published or offered line (see command-center.md).
