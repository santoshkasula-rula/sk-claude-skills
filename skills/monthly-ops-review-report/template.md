# Operational Review for Partnerships and MarTech for {{Month}} {{Year}}

## Executive Summary

{{One or two plain sentences with the headline: number of SEVs across the four teams, how fast they were fixed, anything open.}}

- **IR-{{id}} (SEV-{{n}}, {{team}}):** {{what happened, how it was found, how fast it reached Stable, what is still unknown.}}

**Detection.** {{N}} of {{total}} SEVs were auto-detected by a monitor. {{Say how each SEV was found (monitor, employee, customer, other) from the incident's detection method. Add one sentence of company-wide context: how many of the month's incidents across the whole company were auto-detected. Use the target month only; never mix in other months.}}

**Uptime.** {{N}} of {{total measured}} SLOs are meeting their target. {{List the ones below target with a one-line reason, and the ones close to target. Do not mention SLOs with no data or not found.}} {{Name the managers tagged. Note if the window is not the calendar month.}} Full SLO detail is on the [Datadog SLO dashboard](https://us5.datadoghq.com/dashboard/fr8-97f-w5d).

### Key numbers

| SEVs | MTTR (to Stable) | MTTD | SEVs auto-detected | Open action items | SLOs meeting target | SLOs below target |
| --- | --- | --- | --- | --- | --- | --- |
| {{n}} | {{avg, or n/a}} | {{avg with "(estimated)" if estimated, or n/a}} | {{N of total}} | {{n}} | {{N of total}} | {{n}} |

## By Team

| Team | Manager | SEVs | MTTR | MTTD | Auto-detected | Open action items | SLOs below target |
| --- | --- | --- | --- | --- | --- | --- | --- |
| [MarTech](#martech) | @Santosh Kasula | {{n}} | {{or n/a}} | {{or n/a}} | {{N of total, or n/a}} | {{n}} | {{n}} |
| [Referrals and Conversions](#referrals-and-conversions) | @Rebecca Krone | {{n}} | {{or n/a}} | {{or n/a}} | {{N of total, or n/a}} | {{n}} | {{n, add "(1 close to target)" if a warning}} |
| [Healthgroups](#healthgroups) | @Anurag Chaudhry | {{n}} | {{or n/a}} | {{or n/a}} | {{N of total, or n/a}} | {{n}} | {{n}} |
| [Employer Portal and EAP](#employer-portal-and-eap) | @Chris Gomes | {{n}} | {{or n/a}} | {{or n/a}} | {{N of total, or n/a}} | {{n}} | {{n}} |
| **All teams** |  | **{{n}}** | **{{avg}}** | **{{avg}}** | **{{N of total}}** | **{{n}}** | **{{n}}** |

n/a means the team had no SEVs in {{Month}}. MTTR is created to Stable. MTTD is when the problem started to when it was detected; where it can only be estimated, the cell says so. Auto-detected means a monitor raised it.

{{Repeat the block below once per team, in this order: MarTech, Referrals and Conversions, Healthgroups, Employer Portal and EAP. The team heading is the team's name only (it is the link target above).}}

## {{Team name}}

**Manager:** @{{Manager}} · **Datadog tag:** `{{tag}}` · **Status:** {{On track, Watch or Needs review}}

{{Status rule: Needs review = the team had a SEV in the month or an SLO is breached. Watch = an SLO is in the warning zone, or the team has open action items. On track = none of those.}}

| SEVs | MTTR | MTTD | Auto-detected | Open action items | SLOs meeting target |
| --- | --- | --- | --- | --- | --- |
| {{n}} | {{or n/a}} | {{or n/a}} | {{N of total, or n/a}} | {{n}} | {{N of total measured for this team}} |

### {{Month}} SEVs

{{If none: "No SEVs in {{Month}}." Otherwise this table, then one short paragraph per SEV: what changed, how it was found, impact, what is unknown.}}

| Link | Severity | Description | Status | MTTR (to Stable) | MTTD | Detection |
| --- | --- | --- | --- | --- | --- | --- |
| [IR-{{id}}](https://us5.datadoghq.com/incidents/{{id}}) | SEV-{{n}} | {{title}} | {{state}} ({{date}}) | {{MTTR}} | {{MTTD, label recorded or estimated, with the evidence}} | {{Auto-detected (monitor) or Manual (employee, customer or other)}} |

### Open action items (Jira)

{{If none: "No open Jira tickets." Otherwise this table, only items still open in Jira, for incidents of the target month and the two months before, and say which incident and date each came from.}}

| Ticket | Description | Incident | Jira status | Assignee |
| --- | --- | --- | --- | --- |
| [KEY-1](https://rula.atlassian.net/browse/KEY-1) | {{summary}} | [IR-{{id}}](https://us5.datadoghq.com/incidents/{{id}}) ({{date}}) | {{status}} | {{assignee}} |

### Action items with no Jira ticket

{{Items written only in comments, AI summaries or postmortem notes. They are neither open nor closed. If none: "None."}}

| Incident | Item | Source |
| --- | --- | --- |
| [IR-{{id}}](https://us5.datadoghq.com/incidents/{{id}}) ({{date}}) | {{item}} | {{where it came from}} |

### SLOs that need attention

{{If none: "Nothing needs attention." Otherwise this table, breached first. The Notes cell holds the facts, then "Review: @Manager.", then the hypothesis. Hypothesis text starts with "Hypothesis (low, medium or high confidence):" and ends with how to confirm it.}}

| SLO | Uptime | Target | Status | Notes |
| --- | --- | --- | --- | --- |
| [{{SLO name}}](https://us5.datadoghq.com/slo?slo_id={{id}}) | {{uptime}} | {{target}} | {{breached or warning}} | **Review: @{{Manager}}.** {{what the data shows}} Hypothesis ({{confidence}} confidence): {{hypothesis}} |

## Team Commitment Before Next Review

### Previous Month's Commitment

|  |  |
| --- | --- |
| **Commitment** | {{from last month's review, or N/A}} |
| **Status** | {{leave blank for the EM, or N/A}} |
| **Notes** | {{why N/A, if so}} |

### This Month's Commitment

*To be completed by EM.*

|  |  |
| --- | --- |
| **Commitment** |  |
| **Why This is the Priority** |  |
| **Success Criteria** |  |
| **Owner** |  |
| **Target Completion** |  |

## References

| Field | Value |
| --- | --- |
| Datadog SLO | [SLO Dashboard - Partnerships & MarTech](https://us5.datadoghq.com/dashboard/fr8-97f-w5d) (`fr8-97f-w5d`) |
{{Add a row "| Datadog Monitor | name and ID |" only if the user gave one. Otherwise leave it out.}}

## Open Questions and Decisions Made Without Input

### Decisions made without human input

Please correct any that are wrong.

- {{Review owners chosen from the owning team; which team each older incident was assigned to; the uptime window; estimates such as MTTD and what they rest on; the date an SLO was read if different; a source used when the first choice could not be read.}}

### Open questions

- {{What is still unknown or needed: causes not found, the publish location, a response-time monitor, missing numbers. Omit this list if empty.}}
