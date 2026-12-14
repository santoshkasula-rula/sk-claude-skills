#!/usr/bin/env python3
"""Check a finished plan before saving or posting to the canvas. Prints problems, exits 1 if any.

Usage: check_plan.py <plan.md> [--canvas]
Checks: required sections, table column counts, no empty "Suggested call" cells, no six competency
sections, em dashes, and (with --canvas) heading depth, headings in lists, mixed list nesting.
"""
import re, sys

path = sys.argv[1]; canvas = "--canvas" in sys.argv
lines = open(path, encoding="utf-8").read().split("\n")
text = "\n".join(lines)
bad = []

for need in ("Top priorities", "Day by day", "Open decisions"):
    if need.lower() not in text.lower():
        bad.append(f"missing section: {need}")
comp = ["Strategic Leadership", "People Leadership", "Execution Leadership", "Technical Leadership", "Cross-functional Influence", "Executive Communication"]
hits = [c for c in comp if re.search(rf"(?m)^#+ .*{re.escape(c)}", text)]
if len(hits) >= 3:
    bad.append("looks like one section per competency: " + ", ".join(hits))
if "—" in text:
    bad.append("contains em dashes")

i = 0
while i < len(lines):
    if lines[i].lstrip().startswith("|"):
        j = i
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            j += 1
        cols = {len(re.findall(r"(?<!\\)\|", l)) for l in lines[i:j]}
        if len(cols) > 1:
            bad.append(f"table at line {i+1}: uneven column counts")
        head = lines[i].lower()
        if "suggested call" in head:
            for k in range(i + 2, j):
                cells = [c.strip() for c in lines[k].strip().strip("|").split("|")]
                if cells and not cells[-1]:
                    bad.append(f"line {k+1}: empty Suggested call")
        i = j
    else:
        i += 1

if canvas:
    for n, l in enumerate(lines, 1):
        if re.match(r"^#{4,}\s", l): bad.append(f"line {n}: heading deeper than ###")
        if re.match(r"^\s*([-*]|\d+\.)\s+#+\s", l): bad.append(f"line {n}: heading inside a list")
    in_code = False
    for n, l in enumerate(lines, 1):
        if l.startswith("```"): in_code = not in_code
        if in_code and n > 1 and re.match(r"^\s{2,}", l) and re.match(r"^\s*[-*]\s", lines[n - 2] or ""):
            bad.append(f"line {n}: code block inside a list")
    for n, l in enumerate(lines, 1):
        if re.match(r"^\s+\d+\.\s", l) and n > 1 and re.match(r"^\s*[-*]\s", lines[n - 2]): bad.append(f"line {n}: numbered list nested in bullets")
        if re.match(r"^\s+[-*]\s", l) and n > 1 and re.match(r"^\s*\d+\.\s", lines[n - 2]): bad.append(f"line {n}: bullets nested in numbered list")

print("\n".join(bad) if bad else "ok")
sys.exit(1 if bad else 0)
