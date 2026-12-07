# Team configuration (update when teams change)

Last confirmed: 2026-12-07. Source: Datadog dashboard `fr8-97f-w5d` ("SLO Dashboard - Partnerships & MarTech") and eng-identity group `partnerships-new-verticals` (director Santosh Kasula).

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

Known SLO IDs: marketing a32df83fcef75acb9c4bbb2294ce51c7; rula-analytics (Segment) fb6430bfbf5e58198e3c83a2b3b82080; partner-service 78d1b13217e35279a5c2aa96a4b87be7; referral-auth cfe5c303cba658ed98c5f2eeda5eec5a; DBT 2.0 0b956a9e3b615876ba3a3877842d04ca; DBT 1.0 d2210aa812c75570a87fd855d298d4d4; interop b1f224fd0b50501cad1e9aa6433fc4c4; zocdoc-api 613d1a5d2b955951803c73437e75e221; partner-scheduling-api 3ac5d8903c695173b6a5b5bf0cd9ad0d; partner-scheduling-egress cd312a121a6d52c4be1b810f8d3ea72b; efax-poller d68d6cd054f35777b356ff1d75bb8dea; efax-processor 76b2cf3686725287be6b9ebfe59d8499; referrals-portal a10121ecea9d55f88cec46990f7a14ff; ehr-arrowhealth-edge 8e44e5a5e805532eae9b155452bcd777; attribution-service 95c6042a07b556eb8b55e7da62deeb9b; medicaid-egress 40cd23eb28bb53e990553e4c45352172; employer-backend (combined) 73c2b8e62e1f50b08cf38f15387f7cf9.

`search_datadog_slos` only returns the current 30-day window. For a past calendar month use `scripts/fetch-slo-history.sh` from the `ops-review` plugin (needs DD_API_KEY and DD_APP_KEY in the environment; never write them to disk).

## Where the breached-SLO evidence came from (reuse these queries)

- employer-backend: metrics `employer_backend.sli.{portal_nav,instantly_ops,webhooks,campaign_launch}.{good,bad}`, summed over the window with `as_count()` and scalar aggregator `sum`. Campaign Launch is bad if 5xx or slower than 2 s.
- referrals-portal: RUM `@type:error env:production service:referrals-portal`, grouped by `@error.message`, `@browser.name`, `@view.url_path`, plus daily counts. HeadlessChrome traffic is automated.
- Logs: `service:<name> env:production status:error` with `use_log_patterns: true`.

## Jira

Site rula.atlassian.net. Open = status category is not Done. Projects seen: PAR, NEV, DEA, MARTECH, HOTPOT, SFDC, SREDV, CASH, PVE.
