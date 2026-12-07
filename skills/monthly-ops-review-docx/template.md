# Operational Review for Partnerships and MarTech for {{Month}} {{Year}}

> DRAFT for review. Covers four teams: MarTech, Referrals and Conversions, Healthgroups, and Employer Portal and EAP. Incident window: {{start}} to {{end}} UTC. Uptime window: {{uptime window}}.

## Executive Summary

{{One or two plain sentences with the headline: number of SEVs, how fast they were fixed, anything open.}}

- **IR-{{id}} (SEV-{{n}}, {{team}}):** {{what happened, how it was found, how fast it reached Stable, what is still unknown.}}

Uptime: {{which SLOs are below target and the one-line reason; which are in the warning zone; note the window is not the calendar month if so; name the managers tagged.}}

## SEVs

| Link | Severity | Description | Status | MTTD | MTTR (to Stable) |
| --- | --- | --- | --- | --- | --- |
| [IR-{{id}}](https://us5.datadoghq.com/incidents/{{id}}) | SEV-{{n}} | {{title}} ({{team}}) | {{state}} ({{date}}) | {{MTTD, label recorded or estimated, with the evidence}} | {{MTTR}} |

### SEV Action Items

Open action items from the last three months of incidents tagged to these teams, with status checked in Jira on {{date}}. Scope: {{incident list}}. Only items still open in Jira are listed.

| ✅ Done? | Link | Description | Incident | Jira status | Assignee | Manager to review |
| --- | --- | --- | --- | --- | --- | --- |
|  | [KEY-1](https://rula.atlassian.net/browse/KEY-1) | {{summary}} | [IR-{{id}}](https://us5.datadoghq.com/incidents/{{id}}) ({{date}}) | {{status}} | {{assignee}} | @{{Manager}} |

{{One line: due dates; which incidents had no open tickets and why.}}

**Action items with no Jira ticket (not counted above).** These came from comments, AI-suggested follow-ups and postmortem notes. Nothing links them to a ticket, so they may be open or closed. Each needs a manager to decide whether to ticket or drop it.

| Incident | Item | Where it came from | Manager to review |
| --- | --- | --- | --- |
| [IR-{{id}}](https://us5.datadoghq.com/incidents/{{id}}) ({{date}}) | {{item}} | {{source}} | @{{Manager}} |

## System Performance (Key Metrics)

| Name | Description | Actual | Target |
| --- | --- | --- | --- |
| System Uptime | Percentage of time the system is operational and accessible | See per-team table below ({{window}}) | 99.9% |
| Average Response Time | Mean time taken to respond to user requests (ms) | {{value or blank}} | < 200 ms |
| MTTR | Mean Time to Recovery (Marked Stable) | {{hrs}} ({{n}} incidents) | 6hrs |
| MTTD | Mean Time to Detect | {{value, label estimated}} |  |

### Uptime by team ({{window}}, read {{date}})

Uptime here means the share of requests or events that did not fail with a server error. Status: ok = meeting target, warning = close to target, breached = below target.

**MarTech** (`martech`)

| SLO | Uptime | Target | Status | Notes |
| --- | --- | --- | --- | --- |

**Referrals and Conversions** (`partnerships-referrals-conversions`)

| SLO | Uptime | Target | Status | Notes |
| --- | --- | --- | --- | --- |

**Healthgroups** (`partnerships-health-groups`)

| SLO | Uptime | Target | Status | Notes |
| --- | --- | --- | --- | --- |

**Employer Portal and EAP** (`epd-partnerships-employer-portal-eap`)

| SLO | Uptime | Target | Status | Notes |
| --- | --- | --- | --- | --- |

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
| Datadog SLO | SLO Dashboard - Partnerships & MarTech (`fr8-97f-w5d`) |
| Datadog Monitor | {{name and ID, or "not provided"}} |

---

### Draft notes (delete before sending)

{{Bullets: anything estimated, anything that could not be read, scope choices, manager inferences, what is still needed.}}
