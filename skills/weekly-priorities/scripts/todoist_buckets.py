#!/usr/bin/env python3
"""Clean a pasted Todoist list and bucket it: overdue, this week, no date.

Usage: todoist_buckets.py <pasted.txt> <monday YYYY-MM-DD>
Dates it understands: ISO (2026-12-14), "Dec 14", "14 Dec", and the words overdue/today/tomorrow.
It only sorts and removes duplicates. The model decides what matters.
"""
import re, sys
from datetime import date, timedelta

path, monday = sys.argv[1], date.fromisoformat(sys.argv[2])
sunday = monday + timedelta(days=6)
MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}

def find_date(s):
    m = re.search(r"\b(20\d\d)-(\d\d)-(\d\d)\b", s)
    if m: return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? (\d{1,2})\b", s, re.I)
    if m: return date(monday.year, MON[m[1].lower()], int(m[2]))
    m = re.search(r"\b(\d{1,2}) (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", s, re.I)
    if m: return date(monday.year, MON[m[2].lower()], int(m[1]))
    return None

seen, over, week, undated = set(), [], [], []
for line in open(path, encoding="utf-8"):
    s = line.strip()
    while True:  # strip stacked prefixes like "- [ ] "
        n = re.sub(r"^(?:[-*•]|\[\s?[xX ]?\s?\]|\d+[.)])\s*", "", s)
        if n == s: break
        s = n
    if not s: continue
    k = re.sub(r"\W+", " ", s.lower()).strip()
    if k in seen: continue
    seen.add(k)
    d = find_date(s)
    low = s.lower()
    if "overdue" in low or (d and d < monday):
        over.append(s)
    elif d and monday <= d <= sunday or "today" in low or "tomorrow" in low:
        week.append(s)
    else:
        undated.append(s)

for name, items in (("Overdue", over), ("Due this week", week), ("No date or later", undated)):
    print(f"## {name} ({len(items)})")
    print("\n".join(f"- {i}" for i in items) or "- none")
    print()
