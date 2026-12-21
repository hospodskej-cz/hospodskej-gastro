# Contracts

Skills never call each other. They hand work over as **typed records**
defined here. A contract is written before either side that uses it, and both
sides cite it.

| Contract | Producer | Consumers |
|---|---|---|
| [venue-dataset](venue-dataset.md) | data-consolidate, custom-connector | every reporting and costing skill |
| [closing-record](closing-record.md) | daily-closing | morning-report, morning-venue-pulse |
| [venue-day-record](venue-day-record.md) | morning-report | morning-venue-pulse (dashboard rows) |
| [invoice-record](invoice-record.md) | invoice-intake | stock-variance, recipe-costing, reorder, supplier-sourcing |
| [stock-variance-record](stock-variance-record.md) | stock-variance | morning-report, root-cause |
| [recipe-cost](recipe-cost.md) | recipe-costing | event-quote, menu-engineering |
| [menu-scenario-manifest](menu-scenario-manifest.md) | menu-engineering | decision-memo |
| [event-intake-form](event-intake-form.md) | event-inquiry-intake | event-quote, event-inquiry-to-quote |
| [incident](incident.md) | incident-writeup | root-cause, incident-register-record |
| [incident-register-record](incident-register-record.md) | incident-writeup, root-cause | Registr incidentů dashboard |
| [supplier-caused-flag](supplier-caused-flag.md) | root-cause | supplier-sourcing |
| [supplier-bid](supplier-bid.md) | supplier-sourcing | supplier-sourcing (comparison), recipe-costing |
| [outage-record](outage-record.md) | equipment-breakdown | morning-report |

## Rules every contract follows

1. **No transformation step between producer and consumer.** The consumer
   reads exactly the producer's shape. If it needs something else, the
   contract changes (and `contract_version` goes up), not the consumer.
2. **Every field declares its missing behaviour**, one of:
   - **Required**: the consumer stops and says which skill supplies it.
   - **Degrades**: the consumer continues and states the limit in words.
   - **Optional**: nothing depends on it.
   "Guess" and "default silently" are not allowed values.
3. **Identifiers carry both forms**: `*_normalized` for joining and
   `*_verbatim` exactly as the source wrote it (a product called `Pilsner 0,5`
   in the POS and `PU 12° 0.5l` on the invoice keeps both).
4. **Every timestamp carries its zone** (ISO 8601 with offset; Prague time
   for venue days). Every business day is a date plus the venue's boundary.
5. **Every quantity carries its unit; every money value its currency and VAT
   basis** (`net` / `gross`).
6. **Every derived field carries provenance**: which source rows or which
   tool call it came from.
7. **Venue scope travels with the payload** (`venue_id` or venue name). One
   record never mixes venues.
8. **Approval state is part of the payload**: `approval_state`
   (`draft` / `approved` / `rejected`), `approved_by` (asked, never inferred,
   else `not given`), `approved_at`.
9. Stored records (`venue-day-record`, `incident-register-record`) are keyed
   so a re-run **overwrites** instead of duplicating.
10. Each contract ends with a worked example.
