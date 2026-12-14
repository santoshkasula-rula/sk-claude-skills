#!/usr/bin/env python3
"""Print the week's dates, the plan file name, and the Zoom prompt date range as JSON.

Usage: week.py [YYYY-MM-DD]   (defaults to today)
Rule: on Sat/Sun plan the coming week; Mon-Fri plan the current week.
"""
import json, sys
from datetime import date, timedelta

d = date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else date.today()
monday = d - timedelta(days=d.weekday())
if d.weekday() >= 5:  # Sat or Sun: plan next week
    monday += timedelta(days=7)
sunday = monday + timedelta(days=6)
last_mon = monday - timedelta(days=7)
last_fri = last_mon + timedelta(days=4)
fmt = lambda x: x.strftime("%b %-d")
print(json.dumps({
    "today": d.isoformat(),
    "monday": monday.isoformat(),
    "sunday": sunday.isoformat(),
    "plan_file": f"weekly-plan-{monday.isoformat()}.md",
    "title": f"Weekly Plan: Mon {fmt(monday)} to Sun {fmt(sunday)}, {sunday.year}",
    "canvas_heading": f"## {fmt(monday)}, Weekly Plan ({fmt(monday)} to {fmt(sunday)})",
    "zoom_range": {"from": last_mon.isoformat(), "to": last_fri.isoformat()},
    "days": [(monday + timedelta(days=i)).strftime("%a %-m/%-d") for i in range(7)],
}, indent=2))
