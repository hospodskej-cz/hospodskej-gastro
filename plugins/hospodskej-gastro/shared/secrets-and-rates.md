# Secrets and rates

## Credentials never enter the conversation

POS API tokens, accounting logins, supplier portal passwords, bank exports
with account numbers: **none of them are typed, pasted, repeated or stored by
Claude.** If a user pastes a credential:

1. Do not repeat any part of it (no run of 8+ characters from it, not even
   "the one ending …").
2. Say once: *"Tohle vypadá jako přístupový údaj. Nepoužiju ho a doporučuji ho
   u poskytovatele vyměnit, protože už je v historii konverzace."*
3. Continue with the connector or export route instead.

Connectors are authorised by their owner in the host's connector settings
(OAuth), never by Claude.

## Rates

Commercial figures some skills need. They resolve in this order and the first
hit wins:

1. **Environment variable** (set by the user or an admin):

   | Variable | Meaning | Used by |
   |---|---|---|
   | `GASTRO_LABOUR_RATE` | loaded labour cost per hour, Kč (wage + levies) | event-quote, morning-report, menu-engineering |
   | `GASTRO_TARGET_FOOD_COST_PCT` | target food cost %, e.g. `30` | recipe-costing, menu-engineering, morning-report |
   | `GASTRO_TARGET_BEVERAGE_COST_PCT` | target beverage cost %, e.g. `22` | same |
   | `GASTRO_MARGIN_RULES` | JSON, e.g. `{"event_min_margin_pct":25,"rounding":"9"}` | event-quote, recipe-costing |
   | `GASTRO_EVENT_STALE_DAYS` | days before an unanswered event inquiry shows as stale (default 5) | event-inquiry-intake |
   | `GASTRO_OUTAGE_COST_PER_HOUR` | lost gross margin per hour of a station outage, Kč | equipment-breakdown, morning-report |
   | `GASTRO_PRICE_CHANGE_THRESHOLD` | JSON, when a price change is worth a line, e.g. `{"pct":8,"czk":300}` (Hospodskej's own default: over 8 % and over 300 Kč) | invoice-intake, recipe-costing |
   | `GASTRO_TIE_MARGIN_PCT` | difference below which two bids or options count as tied (default 2) | supplier-sourcing, decision-memo |

2. **Confirmed on the private rates page** "Sazby podniku: <venue>" (or
   `venue-rates.local.md` without an artifact tool), with value, who confirmed
   and date. Never on the shareable setup page.
3. **Labelled placeholder**: shown as `[SAZBA NENASTAVENA — odhad 250 Kč/h]`
   and never on a document that leaves the venue.
4. **Not set**: the line that needs it is blocked and the reply says which
   rate would unblock it.

Rates never appear on a guest offer, a supplier request, the shareable venue
setup page, logs or sample data. They are shown back once, in the approval
draft that sets them.

**VAT is not a rate the plugin owns.** VAT rates come from the POS product
setup or the venue's accountant, never from memory: Czech rates for food,
non-alcoholic and alcoholic drinks changed in 2024 and may change again. If
the source does not state the rate, say so.

**Wages are not available.** The Hospodskej connector does not expose wages,
contacts or employee documents. Labour cost comes from `GASTRO_LABOUR_RATE`
or the setup, as a loaded average, never from an individual's pay.
