#!/usr/bin/env python3
"""Turn raw calendar events into a compact week view: per-day agenda, overlaps, focus blocks, personal time.

Usage: calendar_analyze.py <events.json> [--tz America/New_York] [--personal "family,personal"]
Input: JSON list of events, or an object with "events"/"items". Each event needs a title
(summary/title/name), start and end (ISO string, or {"dateTime": ...}), optional calendar name.
Events from a calendar whose name contains a --personal keyword are treated as personal time.
Output is markdown: agenda per day, an overlaps table with blank "Suggested call" cells for the
model to fill in, focus blocks, and personal time away. Judgment (what to keep or skip) stays with the model.
"""
import json, sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

a = sys.argv[1:]
path = a[0]
tz = ZoneInfo(a[a.index("--tz") + 1] if "--tz" in a else "America/New_York")
personal_kw = [k.strip().lower() for k in (a[a.index("--personal") + 1] if "--personal" in a else "family,personal,kids,home").split(",")]

data = json.load(open(path, encoding="utf-8"))
if isinstance(data, dict):
    data = data.get("events") or data.get("items") or []

def when(v):
    if isinstance(v, dict):
        v = v.get("dateTime") or v.get("date")
    if v is None:
        return None, True
    allday = len(v) == 10
    dt = datetime.fromisoformat(v.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=tz)
    return dt.astimezone(tz), allday

ev = []
for e in data:
    s, sad = when(e.get("start")); en, _ = when(e.get("end"))
    if s is None:
        continue
    title = e.get("summary") or e.get("title") or e.get("name") or "(no title)"
    org = e.get("organizer")
    cal = str(e.get("calendar") or e.get("calendarName") or (org.get("displayName", "") if isinstance(org, dict) else ""))
    declined = any(x.get("self") and x.get("responseStatus") == "declined" for x in e.get("attendees", []) if isinstance(x, dict))
    if declined:
        continue
    ev.append({"title": title, "s": s, "e": en or s + timedelta(hours=1), "allday": sad,
               "personal": any(k in cal.lower() or k in title.lower() for k in personal_kw)})
ev.sort(key=lambda x: x["s"])

t = lambda d: d.strftime("%-I:%M%p").lower().replace(":00", "")
days = sorted({x["s"].date() for x in ev})

print("## Agenda")
for d in days:
    print(f"\n**{d.strftime('%a %-m/%-d')}**")
    for x in ev:
        if x["s"].date() == d:
            tag = " (personal)" if x["personal"] else ""
            span = "all day" if x["allday"] else f"{t(x['s'])}-{t(x['e'])}"
            print(f"- {span}: {x['title']}{tag}")

work = [x for x in ev if not x["personal"] and not x["allday"]]
print("\n## Overlaps (work vs work, and work vs personal)")
timed = [x for x in ev if not x["allday"]]
clusters = []  # merge chains of overlapping events on the same day into one row
for x in timed:
    if clusters and clusters[-1][0].date() == x["s"].date() and x["s"] < clusters[-1][1]:
        clusters[-1][1] = max(clusters[-1][1], x["e"]); clusters[-1][2].append(x)
    else:
        clusters.append([x["s"], x["e"], [x]])
rows = [c for c in clusters if len(c[2]) > 1 and any(not g["personal"] for g in c[2])]
if rows:
    print("| Slot | Conflict | Suggested call |\n|---|---|---|")
    for s0, e0, g in rows:
        print(f"| {s0.strftime('%a')} {t(s0)} to {t(e0)} | {'; '.join(x['title'] + (' (personal)' if x['personal'] else '') for x in g)} | |")
else:
    print("None found.")

print("\n## Focus blocks")
fb = [x for x in ev if "focus" in x["title"].lower()]
print("\n".join(f"- {x['s'].strftime('%a')} {t(x['s'])}-{t(x['e'])}: {x['title']}" for x in fb) or "None found.")

print("\n## Personal time away from work")
pt = [x for x in ev if x["personal"] and not x["allday"]]
print("; ".join(f"{x['s'].strftime('%a')} {t(x['s'])} to {t(x['e'])}" for x in pt) or "None found.")
