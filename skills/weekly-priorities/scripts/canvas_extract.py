#!/usr/bin/env python3
"""Pull only what the weekly plan needs out of a huge briefs-canvas tool result.

Usage: canvas_extract.py <saved-tool-result-file> [--newest N] [--keep-links] [--max-chars N]

Prints:
  1. a JSON line: canvas_id, previous_month_link, entry headings (newest first),
     and the section_id of the newest entry heading (the target for a prepend).
  2. the text of the latest Morning, Weekly and Evening entries (plus up to N newest in total),
     with markdown links reduced to their text unless --keep-links.
Section IDs change after every canvas update, so re-run on a fresh read before prepending.
"""
import json, re, sys

args = sys.argv[1:]
path = args[0]
newest = int(args[args.index("--newest") + 1]) if "--newest" in args else 3
max_chars = int(args[args.index("--max-chars") + 1]) if "--max-chars" in args else 6000
keep_links = "--keep-links" in args

raw = open(path, encoding="utf-8").read()
data = json.loads(raw)
if isinstance(data, list):  # MCP wrapper: [{"type":"text","text":"{...}"}]
    data = json.loads(data[0]["text"])
md = data["markdown_content"]
idmap = data.get("section_id_mapping", {})

m = re.search(r"Previous month: \[[^\]]*\]\(([^)]+)\)", md)
prev_link = m.group(1) if m else None

# split into entries at "## " headings that come after "# Briefs"
start = md.find("\n# Briefs")
body = md[start:] if start >= 0 else md
parts = re.split(r"(?m)^(?=## )", body)
entries = [(p.split("\n", 1)[0].strip(), p) for p in parts if p.startswith("## ")]
headings = [h for h, _ in entries]

def pick(kind):
    for h, p in entries:
        if kind.lower() in h.lower():
            return h, p
    return None

chosen, seen = [], set()
for kind in ("Morning", "Weekly", "Evening"):
    hit = pick(kind)
    if hit and hit[0] not in seen:
        chosen.append(hit); seen.add(hit[0])
for h, p in entries[:newest]:
    if h not in seen:
        chosen.append((h, p)); seen.add(h)
order = {h: i for i, h in enumerate(headings)}
chosen.sort(key=lambda x: order[x[0]])

newest_id = next((k for k, v in idmap.items() if entries and v.strip() == entries[0][0]), None)
print(json.dumps({
    "canvas_id": data.get("canvas_id"),
    "previous_month_link": prev_link,
    "entry_headings_newest_first": headings[:15],
    "newest_heading": headings[0] if headings else None,
    "newest_heading_section_id": newest_id,
    "total_chars_in_canvas": len(md),
}))
link = re.compile(r"\[([^\]]+)\]\((?:https?://)[^)]+\)")
for h, p in chosen:
    t = p if keep_links else link.sub(r"\1", p)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    if len(t) > max_chars:
        t = t[:max_chars] + "\n[...trimmed...]"
    print("\n" + t)
