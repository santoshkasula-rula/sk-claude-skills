# sk-claude-skills

Personal [Claude Code](https://claude.ai/code) skills.

## Structure

```
skills/
  <skill-name>/
    SKILL.md       # skill definition and prompt
    scripts/       # optional helper scripts
```

## Usage

To install a skill into a Claude Code project, copy the relevant `SKILL.md` into your project's `.claude/skills/` directory, or reference it in your global Claude settings.

## Skills

| Skill | Description |
|-------|-------------|
| [estimate-effort](skills/estimate-effort/SKILL.md) | Turns a spec and technical structure into an AI-assisted estimate — slices tasks, sorts them into agent-ready (A) and human-led (B), then groups them into dated milestones with wait-time assumptions and a RAD. `--lite` handles PRD plus transcript when no spec exists |
| [epic-story-builder](skills/epic-story-builder/SKILL.md) | Turns an Effort Breakdown Analysis into weekly-demo-sized Epics and Stories for Jira |
| [llm-assisted-effort-estimate](skills/llm-assisted-effort-estimate/SKILL.md) | Strategic engineering thought partner using HIE + RAD-E + PERT frameworks — produces a leadership-ready report with confidence scores, delivery trade-offs, and probabilistic effort ranges |
| [sprint-goals](skills/sprint-goals/SKILL.md) | Generates a unified sprint goals summary across PAR, MARTECH, DEA, and NEV boards — synthesizes active sprint tickets into focus areas, blockers, and a leadership summary |
| [weekly-eng-report](skills/weekly-eng-report/SKILL.md) | Weekly Engineering Leader report aggregating GitHub PR velocity, Jira sprint health, H2 OKR alignment, and blockers across PAR, DEA, NEV, and MARTECH teams |
| [team-deployment-frequency](skills/team-deployment-frequency/SKILL.md) | Per-team merged PRs and pooled deployment frequency (DORA-style deploy counts) across all repos a GitHub team touches, plus a weekly PR/deploy correlation scatter chart with Pearson r per team |
| [incident-postmortem-summary](skills/incident-postmortem-summary/SKILL.md) | Summarizes Datadog incidents under Santosh's teams — root cause, lessons learned, and Jira-enriched action items per incident, plus a cross-incident executive summary |
| [one-pager-to-spec](skills/one-pager-to-spec/SKILL.md) | Converts a product one-pager into a concise requirements spec with user journey, numbered functional requirements, and a Mermaid end-to-end flowchart |
| [prd-and-technical-design](skills/prd-and-technical-design/SKILL.md) | Assembles one combined PRD + Technical Design (+ optional estimate) with a shared glossary, stable FR/NFR IDs, named increments and options, and requirement-to-design-to-effort traceability |
| [spec-to-estimate-summary](skills/spec-to-estimate-summary/SKILL.md) | Turns a spec, technical design, and estimates doc into one self-contained HTML project brief with architecture flow diagrams and per-milestone effort estimates with rationale |
| [weekly-priorities](skills/weekly-priorities/SKILL.md) | Sets weekly priorities from the monthly Slack briefs canvas, a pasted Zoom summary and Todoist list, and the week's calendar. Writes a short plan (priorities, day by day, calendar conflicts, open decisions) and can add it to the canvas. Helper scripts do the date math, trimming, sorting and checks locally to keep model cost down |

## Plugins

Some skills are also packaged as installable plugins under `plugins/`, listed in `.claude-plugin/marketplace.json` (`weekly-eng-report`, `incident-postmortem-summary`).
