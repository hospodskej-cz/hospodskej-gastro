# Connectors and sources

**"The data" for a venue is one of three things, in this order of
preference: the Hospodskej connector, another connector the venue has, or
files.** Files are the designed floor, not a degraded mode: a POS export, an
invoice PDF or a photo of a count sheet is a valid source on day one.

**A connector is live only when its tools exist in this session and return.**
A connector listed in the setup but absent from the session is reported as
*"Hospodskej konektor v této relaci není"*, and the skill takes the file
route. Never claim a connector was tried when its tools were not called.

## The Hospodskej connector

Read-only, one venue (the one chosen when it was connected), Czech answers,
amounts in Kč, dates `YYYY-MM-DD` in Prague time. It is enabled by the user in
Claude's connector settings (OAuth); the plugin does not declare it, because
the sign-in is per account. It never returns wages, employee contacts or
employee documents, and it changes nothing: changes are made in the
Hospodskej app.

Tool names below are bare; a session shows them with a host prefix.

| Job | Tools |
|---|---|
| Venue and day context | `get_restaurant_info`, `get_day_context`, `get_day_overview`, `get_dashboard_summary` |
| Revenue and POS | `get_revenue`, `get_pos_voids_summary`, `list_cancelled_pos_bills`, `get_open_period_payments` |
| Closing (uzávěrka) | `list_closings`, `get_closing`, `analyze_closing`, `investigate_closing`, `compare_closings`, `get_closing_checklist_status`, `list_cash_operations` |
| Stock | `list_stock_items`, `get_stock_item`, `list_stock_movements`, `list_low_stock`, `list_expiring_stock`, `analyze_stock_health`, `list_stock_counts`, `get_stock_count`, `analyze_write_offs` |
| Purchasing | `list_suppliers`, `list_invoices`, `get_invoice`, `list_invoice_backlog`, `analyze_invoice_intake`, `list_order_suggestions` |
| Recipes and cost | `list_recipes`, `get_recipe`, `estimate_recipe_cost` |
| Forecast and analytics | `get_sales_forecast`, `get_analytics_card`, `list_analytics_insights` |
| People and shifts | `list_shifts`, `list_shift_templates`, `who_is_on_shift`, `get_employee_attendance`, `investigate_attendance_day`, `list_pending_attendance_requests` |
| Kitchen work and tasks | `list_prep_tasks`, `list_tasks`, `get_task`, `list_hot_tickets` |
| Knowledge (SOPs) | `search_wiki`, `get_wiki_article` |
| Calendar | `list_events` |

Rules for reading it:

- **Scope every call to a window.** Pass explicit dates; never ask for "all".
- **A tool's own total is that tool's claim.** Quote it as *"podle
  get_revenue"*; derive anything further in code (computed-figures.md).
- **An `investigate_*` or `analyze_*` result is analysis, not raw data.** Use
  it as a lead and check it against the list/get tools before it becomes a
  finding.
- **Missing in a result is missing, not zero** (absent-is-not-zero.md).
- **Know what a tool does not return.** There is no bill-line tool: revenue,
  voids and cancelled bills come as summaries, so anything that needs sales
  per product or per bill line (menu mix, stock deduction checks) needs a POS
  export. `list_stock_counts` returns full
  inventories only, not zrcadlo spot checks; ask for the spot-check sheet as a
  photo or export. `list_suppliers` gives name, contact
  and lead time, not order days or cut-off times; those come from the venue
  setup, which onboarding collects. Hospodskej suppliers carry no IČO, so
  match suppliers on IČO when a document has one, else on the normalised name
  (letters and digits, legal form such as s.r.o. dropped).

## POS and other venue systems

Hospodskej itself integrates with these POS and booking systems, so their
data may already arrive through the Hospodskej connector. Without Hospodskej,
use their exports or `custom-connector`.

| Kind | Systems seen in Czech venues | Usual route without a connector |
|---|---|---|
| POS (pokladna) | Dotykačka, Storyous, HUGO POS, HARSYS | daily CSV/XLSX export of bills and items; the POS "uzávěrka" print |
| Cashless / festival | NFCtron | event export |
| Reservations | DISH (Hospodskej reads its reservations), Bookio (Hospodskej stores the login, reads nothing yet) | reservation export |
| Accounting | Pohoda, Money S3, ABRA Flexi, iDoklad, Fakturoid | XML/CSV export from the accountant |
| Card terminal | bank / acquirer portal (GP webpay, ČSOB, KB SmartPay, Global Payments, Worldline) | daily settlement report |
| Suppliers | Makro, wholesalers, breweries, local farms | invoice PDF / ISDOC / photo |

The skill never logs in anywhere. Portal access is the user's; Claude reads
what the user exports or what a connector returns.

## Files

A file is identified by its name and header row, never by its name alone.
Unrecognised files are named and set aside, not guessed at. A file dragged
into the conversation is recorded in setup as "ručně, ne pravidelně" (manual,
not scheduled).
