# Contracts

Skills never call each other. They hand work over as **typed records**, and
both sides cite the contract: `<name>.md` in this folder.

| Contract | Producer | Consumers |
|---|---|---|
| venue-dataset | data-consolidate, custom-connector | every reporting and costing skill |
| closing-record | daily-closing | morning-report, morning-venue-pulse |
| venue-day-record | morning-report | morning-venue-pulse |
| invoice-record | invoice-intake | stock-variance, recipe-costing, reorder, supplier-sourcing |
| stock-variance-record | stock-variance | morning-report, root-cause |
| recipe-cost | recipe-costing | event-quote, menu-engineering |
| menu-scenario-manifest | menu-engineering | decision-memo |
| event-intake-form | event-inquiry-intake | event-quote, event-inquiry-to-quote |
| incident | incident-writeup | root-cause, incident-register-record |
| incident-register-record | incident-writeup, root-cause | Registr incidentů dashboard |
| supplier-caused-flag | root-cause | supplier-sourcing |
| supplier-bid | supplier-sourcing | supplier-sourcing (comparison), recipe-costing |
| outage-record | equipment-breakdown | morning-report |

## Rules every contract follows

1. **No transformation step between producer and consumer.** If the consumer
   needs another shape, the contract changes (and `contract_version` goes
   up), not the consumer.
2. **Every field declares its missing behaviour**, one of:
   - **Required**: the consumer stops and says which skill supplies it.
   - **Degrades**: the consumer continues and states the limit in words.
   - **Optional**: nothing depends on it.
   "Guess" and "default silently" are not allowed values.
3. **Identifiers carry both forms**: `*_normalized` for joining and
   `*_verbatim` exactly as the source wrote it.
4. **Every timestamp carries its zone** (ISO 8601 with offset; Prague time
   for venue days). Every business day is a date plus the venue's boundary.
5. **Every quantity carries its unit; every money value its currency and VAT
   basis** (`net` / `gross`).
6. **Every derived field carries provenance**: its source rows or tool call.
7. **Venue scope travels with the payload** (`venue_id` or venue name). One
   record never mixes venues.
8. **Approval state is part of the payload**: `approval_state`
   (`draft` / `approved` / `rejected`), `approved_by` (asked, never inferred,
   else `not given`), `approved_at`.
9. Stored records (`venue-day-record`, `incident-register-record`) are keyed
   so a re-run **overwrites**.
10. The field tables are the contract; an example only illustrates them.
