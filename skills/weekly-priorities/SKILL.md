---
name: weekly-priorities
description: Set Santosh's weekly priorities. Reads the monthly Slack briefs canvas, takes a pasted Zoom weekly summary and a pasted Todoist list, checks the week's calendar, and writes a short weekly plan (top priorities, day by day, calendar conflicts, open decisions), then offers to add it to the briefs canvas. Use when asked to "plan my week", "set weekly priorities", "weekly plan", or on a Sunday or Monday morning.
---

# Weekly priorities

Turn four inputs into one weekly plan that is easy to act on. The plan is a way to decide what matters this week, not a report.

## Keep the model's work small (cost rule)

Scripts in `scripts/` (next to this file) do the sorting, date math, overlap finding, trimming, and checking. Use them whenever they apply, and only use the model for judgment: which items matter, what to suggest, what to say. Run them with `python3 -I <script>` (standard library only, no installs). Never paste a large source into the conversation if a script can cut it down first. If a script fails, say so in one line and fall back to doing that step by hand.

| Script | Does | Replaces |
|---|---|---|
| `week.py` | Monday to Sunday dates, plan file name, canvas heading, Zoom date range | date math |
| `canvas_extract.py` | Cuts a 100K+ character canvas down to the newest morning, weekly, and evening entries, strips link URLs, finds the section ID for the prepend | reading the whole canvas |
| `todoist_buckets.py` | Removes duplicates and sorts pasted Todoist items into overdue, this week, no date | sorting the paste |
| `calendar_analyze.py` | Per-day agenda, overlap table, focus blocks, personal time | scanning events for clashes |
| `check_plan.py` | Checks required sections, table shape, canvas formatting rules, em dashes | proofreading |

## How to write the plan

- Plain, human language. No jargon, no robotic phrasing. A busy engineering leader should get it in one read.
- Start with the answer: the week in one line, then the top priorities.
- Do not invent facts or decisions. When a source was empty or not read, say so in the plan. When a choice is still open, call it "a possible approach", not a decision.
- Keep it short enough to read in a few minutes. Details go in "Other items", not in the top of the plan.

## Leadership lenses

Use these to spot signals, patterns, and chances to lead better. They are lenses, not sections. Never write six sections, one per competency.

Six competencies: Strategic Leadership, People Leadership, Execution Leadership, Technical Leadership, Cross-functional Influence, Executive Communication.

Tag priorities with the numbered leadership goals so the link stays visible:

1. Maximize business impact through engineering: shipped features, critical issues resolved, teams unblocked, technical decisions with business consequence, metrics moved.
2. Build a high-performing engineering organization: hiring, retention signals, team health, process improvements, performance conversations, team velocity.
3. Multiply leaders by coaching, empowering, and developing others: 1:1 themes, delegation wins, people stretched or unblocked, promotions, feedback given.
4. Strengthen cross-functional influence, trust, and alignment: product, design, data, ops, and leadership relationships; alignment reached; conflicts resolved.
5. Design scalable systems, processes, and culture: process fixes, tooling, documentation, hiring pipelines, rituals, org design.

## Steps

Work in this order. Ask for the pasted inputs up front so the user can gather them while you read the rest.

### 1. Set the week

Run `python3 -I scripts/week.py` (optionally with a date). It returns the Monday-to-Sunday dates (the coming week if run on a weekend, otherwise the current week), the plan file name, the canvas heading, and last week's date range for the Zoom prompt. Use those values as given.

### 2. Ask for the two pasted inputs

Say what you need, give the Zoom prompt below, and carry on reading the other sources while waiting.

**Zoom weekly summary.** Give the user this prompt to run in Zoom AI Companion (or their meeting-summary tool) over last week's meetings:

> Review my meetings from [Monday date] to [Friday date]. Keep only the meetings that matter to these five leadership goals: (1) business impact through engineering, (2) a high-performing engineering organization (hiring, retention, team health, process, performance), (3) coaching and developing other leaders, (4) cross-functional trust and alignment, (5) scalable systems, processes, and culture.
>
> For each relevant meeting give: the meeting name and date; the decisions made; the open questions; the follow-ups with owner and due date (mark the ones I own); any risk, escalation, or launch date mentioned; and which goal number(s) it supports. Add a short list at the end of people-related threads I should close (promotions, role changes, departures, hiring) and any dates I need to protect. Quote nothing sensitive word for word. If a meeting has no transcript or summary, list it under "No summary available" instead of guessing.

**Todoist.** Ask: "Paste your Todoist list, or just the items that should influence this week: overdue, due this week, and anything you are carrying over. Rough notes are fine."

Save the paste to a temp file and run `python3 -I scripts/todoist_buckets.py <file> <monday>`. Work from its three buckets, not the raw paste.

### 3. Read the Slack canvas

The user keeps a monthly running-log canvas where Slackbot adds morning and evening briefs, newest first. Ask for the link if you do not have this month's. If it is a new month, also look at the "Previous month" link at the top for the last entries.

- Call `slack_read_canvas`. The result is often very large (over 100K characters) and gets saved to a file, whose path is in the error message. Do not read that file directly.
- Run `python3 -I scripts/canvas_extract.py <saved-file>`. It prints a JSON line (canvas ID, previous-month link, entry headings, the newest heading and its section ID) followed by the latest morning, weekly, and evening entries with link URLs removed. Read only that output. Add `--newest 5` for more entries or `--keep-links` if you need a source link.
- If the result was small enough to come back inline, write it to a temp file first and run the same script.
- Note any entry you skipped, and say so in the plan ("Dec 7 to 10 entries were not read").
- Pull out: carry-overs, promises the user made, decisions waiting on them, what their manager is focused on, and repeating themes.

### 4. Check the calendar

Use the Google Calendar tools. Include work and family or personal calendars.

- List events for the whole week, Monday to Sunday, from every calendar (work, family, personal).
- Save the events as JSON to a temp file and run `python3 -I scripts/calendar_analyze.py <file>`. Add `--personal "family,kids"` to match the user's personal calendar names. It prints the agenda per day, an overlap table with an empty "Suggested call" column, focus blocks, and personal time away.
- Do the judgment part yourself: fill in one suggested call per overlap (keep, move, skip and ask for notes) and decide which 1:1s could move. These are suggestions only.
- Use the focus blocks for the real priorities, and keep the personal-time line in the plan so nothing is scheduled over it.

### 5. Optional: open threads

If email or Slack would help, scan for replies the user owes and anything waiting on someone else. Keep this to a short list. Skip it if the canvas and Zoom summary already cover it.

### 6. Put it together

Look across all inputs for signals and patterns, then pick no more than five top priorities. A good priority is something only the user can close, or something with a date. Prefer items that appear in more than one source (canvas, Zoom, Todoist).

Use this structure. Drop a section if it has nothing real in it.

1. **Title and sources line.** "Weekly Plan: Mon X to Sun Y". One line saying what was read and what was not.
2. **The week in one line.**
3. **Top priorities.** Table: number, priority, leadership goal, when.
4. **Day by day.** Short bullets per day, tied to calendar times. Put the big priorities in the focus blocks.
5. **Calendar conflicts and suggested calls.** Table: slot, conflict, suggested call. Then personal time away.
6. **Deep dive, only if one item needs a decision this week** (for example a vendor renewal). State what the sources say, what is unknown, a possible approach with pros and cons, and a fallback. Label it clearly as a possible approach.
7. **Other items.** Overdue admin, replies owed, waiting-on, low-urgency carryover, open RSVPs.
8. **From last week's meetings.** Short groups: security or incident follow-through, launches and dates to protect, people threads to close, process themes. Include a "Gap in the source" line for meetings that came back empty.
9. **Leadership development focus.** One line, based on a pattern you actually saw in the inputs (for example, "ask for a proposed owner and date before weighing in"). Do not make one up.
10. **How to know the week worked.** Four or five checkable outcomes.
11. **Open decisions for you.** Numbered, each phrased as a question the user can answer in a sentence.

Visuals: add a Mermaid diagram only when it clarifies something (for example a decision flow). Do not add decorative diagrams.

### 7. Check, save, and share

- Write the plan to the file name from `week.py`.
- Run `python3 -I scripts/check_plan.py <file> --canvas` and fix whatever it reports (empty suggested calls, uneven tables, too-deep headings, em dashes) before showing the plan. Write the plan canvas-safe from the start so the same text works in the file and the canvas.
- Show the user the top priorities and the open decisions in the chat, with the file path.
- Offer to add the plan to the briefs canvas. If they say yes:
  - Section IDs change after every update, so read the canvas again and run `canvas_extract.py` on the new file to get a fresh `newest_heading_section_id`.
  - Use `slack_update_canvas` with `prepend` on that section ID, so the plan sits at the top of "# Briefs".
  - Use the `canvas_heading` from `week.py` as the heading.
  - Drop the plan's own `#` title line (the canvas heading replaces it) and make the plan's section headings `###`.
  - Canvas rules: headings only `#` to `###`, so use bold labels for day names. No headings or code blocks inside lists. Checklists use `- [ ]`.
  - Do not edit or remove existing entries. Do not create a new canvas unless the user asks.
  - Return the canvas link.

## Things to avoid

- Writing a report section per leadership competency.
- Task lists for every small to-do. Group low-urgency items under "Other items".
- Presenting a guess as a decision, or filling gaps from meetings that came back empty.
- Reading a whole canvas, Todoist paste, or event list into the conversation when a script can cut it down first.
- Moving or accepting calendar events. Only suggest.
- Posting anywhere except the user's own briefs canvas, and only after they say yes.
