# Team configuration (update when teams change)

Last confirmed: 2026-12-08. Source: Datadog dashboard `fr8-97f-w5d` ("SLO Dashboard - Partnerships & MarTech") and eng-identity group `partnerships-new-verticals` (director Santosh Kasula).

## Teams, Datadog team tags, managers

| Team (dashboard name) | Datadog team tag(s) on SLOs/incidents | Manager | Services |
| --- | --- | --- | --- |
| MarTech | `martech` | Santosh Kasula | marketing, rula-analytics |
| Referrals and Conversions | `partnerships-referrals-conversions` (interop uses `epd-partnerships`) | Rebecca Krone | partner-service, referral-auth, direct-booking-tool (DBT 2.0), booking-ui (DBT 1.0), interop |
| Healthgroups | `partnerships-health-groups` (zocdoc-api uses `patient-matching`) | Anurag Chaudhry | zocdoc-api, partner-scheduling-api, partner-scheduling-egress, interop, efax-poller, efax-processor, referrals-portal, ehr-arrowhealth-edge, attribution-service, medicaid-egress |
| Employer Portal and EAP | `epd-partnerships-employer-portal-eap` (older SLOs use `partner-new-verticals`) | Chris Gomes | employer-backend, employer-portal |

Incident tags used to find incidents (current four plus older group tags, because older incidents are tagged to the old names):
`martech, partnerships-referrals-conversions, partnerships-health-groups, epd-partnerships-employer-portal-eap, partner-new-verticals, epd-partnerships, partner-growth-activation, partner-onboarding-integrations, partner-platform, partnerships-core, partnerships-deals, new-verticals, partnership-growth-activation`

Old group → manager (for action items on older incidents), from eng-identity: partner-platform and partnership-growth-activation (Jira PAR, MARTECH) → Rebecca Krone; new-verticals (Jira NEV) and partner-onboarding-integrations (Jira DEA) → Anurag Chaudhry; martech incidents → Santosh Kasula; employer portal / EAP → Chris Gomes. These are inferences. Flag them in the output for the user to correct.

## SLOs (all target 99.9% over 30 days unless noted)

Search query for all of them (search_datadog_slos, page_size 100):
`service:marketing OR service:rula-analytics OR service:partner-service OR service:referral-auth OR service:direct-booking-tool OR service:interop OR service:zocdoc-api OR service:partner-scheduling-api OR service:partner-scheduling-egress OR service:efax-poller OR service:efax-processor OR service:referrals-portal OR service:ehr-arrowhealth-edge OR service:attribution-service OR service:medicaid-egress OR service:employer-backend OR service:employer-portal`

Two extra searches to run and merge by SLO ID (the service query above misses some):
- `DBT` (finds the DBT 1.0 SLOs on booking-ui and DBT 2.0)
- `team:(<every team tag in the list below, joined with OR>)`

DBT SLOs: DBT 2.0 availability (`direct-booking-tool`, 30-day window) and DBT 1.0 page requests (`d2210aa812c75570a87fd855d298d4d4`, 30-day and 7-day windows) are on the dashboard and in scope. DBT 1.0 Hold booking success (`1a0e613caab7592ea6f3a56ec4902f1f`, tagged `product:dbt-1.0`) is not on the dashboard, so it is out of scope for the review; its counters carry no environment tag. For November 2026 it measured about 99.68% for the calendar month and fell much lower in early December after a burst of failures on Dec 1. Report it in chat only.

Known SLO IDs: marketing a32df83fcef75acb9c4bbb2294ce51c7; rula-analytics (Segment) fb6430bfbf5e58198e3c83a2b3b82080; partner-service 78d1b13217e35279a5c2aa96a4b87be7; referral-auth cfe5c303cba658ed98c5f2eeda5eec5a; DBT 2.0 0b956a9e3b615876ba3a3877842d04ca; DBT 1.0 d2210aa812c75570a87fd855d298d4d4; interop b1f224fd0b50501cad1e9aa6433fc4c4; zocdoc-api 613d1a5d2b955951803c73437e75e221; partner-scheduling-api 3ac5d8903c695173b6a5b5bf0cd9ad0d; partner-scheduling-egress cd312a121a6d52c4be1b810f8d3ea72b; efax-poller d68d6cd054f35777b356ff1d75bb8dea; efax-processor 76b2cf3686725287be6b9ebfe59d8499; referrals-portal a10121ecea9d55f88cec46990f7a14ff; ehr-arrowhealth-edge 8e44e5a5e805532eae9b155452bcd777; attribution-service 95c6042a07b556eb8b55e7da62deeb9b; medicaid-egress 40cd23eb28bb53e990553e4c45352172; employer-backend (combined) 73c2b8e62e1f50b08cf38f15387f7cf9.

The dashboard has 18 tiles but 17 distinct SLOs (interop is under both Referrals and Conversions and Healthgroups); the 17 ids above are the whole scope, and the list is read from the dashboard definition each month. Last checked 2026-12-08.

`search_datadog_slos` only returns the current 30-day window. For a past calendar month use `scripts/fetch-slo-history.sh` from the `ops-review` plugin (needs DD_API_KEY and DD_APP_KEY in the environment; never write them to disk).

## Where the breached-SLO evidence came from (reuse these queries)

- employer-backend: metrics `employer_backend.sli.{portal_nav,instantly_ops,webhooks,campaign_launch}.{good,bad}`, summed over the window with `as_count()` and scalar aggregator `sum`. Campaign Launch is bad if 5xx or slower than 2 s.
- referrals-portal: RUM `@type:error env:production service:referrals-portal`, grouped by `@error.message`, `@browser.name`, `@view.url_path`, plus daily counts. HeadlessChrome traffic is automated.
- DBT 2.0 (`service:direct-booking-tool`): metric `trace.fastify.request.errors` and `.hits` with `as_count()`, daily (interval 86400000), to see which days hold the errors. Then `aggregate_spans` on `service:direct-booking-tool env:production operation_name:fastify.request status:error`, grouped by `resource_name` and `@http.status_code`, then by `@error.type` and `@error.message`. Then `search_datadog_spans` with `custom_attributes: ["error.*","http.*","version"]` to read samples (look at `http.useragent`; curl means manual testing). Total requests can be inferred as allowed errors divided by 0.1%, where allowed errors = errors so far divided by (1 minus budget remaining). If the daily metric shows errors on days with no retained error spans, say so.
- Logs: `service:<name> env:production status:error` with `use_log_patterns: true`.

## Jira

Site rula.atlassian.net. Open = status category is not Done. Projects seen: PAR, NEV, DEA, MARTECH, HOTPOT, SFDC, SREDV, CASH, PVE.

## Confluence

Review pages go under "Operational Review - Partnerships and MarTech" (page id `2415034389`, space key `4c8dcdaf05984775bc845fd75c5bdc19`, Partnerships Team space). Child title pattern: `Operational Review - Partnerships and MarTech - <Month> <Year>`. The November 2026 review (page `2415460364`) is the first one, so it has no previous commitment.

Real Confluence mentions use account ids kept in `scripts/confluence_helpers.py` (`MENTIONS`): Rebecca Krone, Anurag Chaudhry, Chris Gomes, Santosh Kasula. Add a new manager there (look the id up with the Atlassian MCP `lookupJiraAccountId`).
