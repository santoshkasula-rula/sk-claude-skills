"""Turn the team-based monthly ops review markdown into one standalone HTML page.

Usage: md-to-html.py <review.md> <out.html>
Stdlib only. Reads report.css next to this script. The page follows the markdown structure:
executive summary with key numbers, a by-team table, one section per team, then commitment,
references and open questions.
"""
import html, os, re, sys

here = os.path.dirname(os.path.abspath(__file__))
md = open(sys.argv[1], encoding="utf-8").read()
out_path = sys.argv[2]
css = open(os.path.join(here, "report.css"), encoding="utf-8").read()
e = html.escape


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


TOK = re.compile(r"\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)|(?<![*\w])\*([^*\n]+)\*(?!\*)|@([A-Z][a-z]+(?: [A-Z][a-z]+)+)")


def inline(t):
    t = t.replace("\\|", "|")
    out, pos = [], 0
    for m in TOK.finditer(t):
        out.append(e(t[pos:m.start()]))
        if m.group(1) is not None:
            out.append("<strong>%s</strong>" % inline(m.group(1)))
        elif m.group(2) is not None:
            out.append('<span class="mono">%s</span>' % e(m.group(2)))
        elif m.group(3) is not None:
            url = m.group(4)
            cls = ' class="mono"' if re.match(r"^(IR|[A-Z]+)-\d+$", m.group(3)) else ""
            out.append('<a%s href="%s">%s</a>' % (cls, e(url, quote=True), e(m.group(3))))
        elif m.group(5) is not None:
            out.append("<em>%s</em>" % e(m.group(5)))
        else:
            out.append('<span class="mention">@%s</span>' % e(m.group(6)))
        pos = m.end()
    out.append(e(t[pos:]))
    return "".join(out)


PILLS = [
    (r"breached", "bad", "✕ breached"), (r"warning", "warn", "! warning"), (r"ok", "ok", "✓ ok"),
    (r"to do", "todo", "To Do"), (r"on track", "ok", "On track"), (r"watch", "warn", "Watch"),
    (r"needs review", "bad", "Needs review"), (r"sev-[12]", "bad", None), (r"sev-3", "warn", None),
    (r"sev-4", "unk", None), (r"auto-detected( \(monitor\))?", "ok", None), (r"manual( \(.*\))?", "warn", None),
]


def pill(cell):
    plain = cell.replace("**", "").strip()
    for pat, cls, label in PILLS:
        if re.fullmatch(pat, plain, flags=re.I):
            return '<span class="pill %s">%s</span>' % (cls, e(label or plain))
    return None


def cell_html(c):
    p = pill(c)
    if p:
        return p
    i = c.find("Hypothesis (")
    if i > 0:
        note, hyp = c[:i].strip(), c[i:]
        k, _, v = hyp.partition(":")
        return inline(note) + '<div class="hyp"><strong>%s:</strong>%s</div>' % (e(k), inline(v))
    return inline(c)


def split_row(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def table(rows, cls=""):
    head, body = rows[0], rows[1:]
    h = "".join("<th>%s</th>" % inline(x) for x in head)
    status_col = next((i for i, x in enumerate(head) if x.strip().lower() == "status"), None)
    trs = []
    for r in body:
        rc = ""
        if status_col is not None and status_col < len(r):
            s = r[status_col].strip().lower()
            rc = ' class="row-bad"' if s == "breached" else ' class="row-warn"' if s == "warning" else ""
        trs.append("<tr%s>%s</tr>" % (rc, "".join("<td>%s</td>" % cell_html(c) for c in r)))
    return '<div class="tw %s"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cls, h, "".join(trs))


def strip(rows, small=False):
    head, vals = rows[0], rows[1]
    tiles = []
    for h, v in zip(head, vals):
        bad = h.lower().startswith("slos below") and v.strip() not in ("0", "")
        bad = bad or (h.lower().startswith("sevs auto") and v.strip().startswith("0 of"))
        tiles.append('<div><span class="n%s">%s</span><span class="l">%s</span></div>' % (" bad-t" if bad else "", inline(v), e(h)))
    return '<div class="strip%s">%s</div>' % (" small-strip" if small else "", "".join(tiles))


def parse(text):
    blocks, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                c = split_row(lines[i])
                if not all(re.fullmatch(r":?-{3,}:?", x) for x in c if x):
                    rows.append(c)
                elif not any(c):
                    pass
                i += 1
            blocks.append(("table", rows))
        elif re.match(r"^#{1,4} ", l):
            n = len(l) - len(l.lstrip("#"))
            blocks.append(("h%d" % n, l[n + 1:].strip()))
            i += 1
        elif l.strip() == "---":
            blocks.append(("hr", ""))
            i += 1
        elif l.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:])
                i += 1
            blocks.append(("ul", items))
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not lines[i].startswith(("|", "#", "- ")):
                para.append(lines[i].strip())
                i += 1
            blocks.append(("p", " ".join(para)))
    return blocks


blocks = parse(md)
title = next(b[1] for b in blocks if b[0] == "h1")
tm = re.match(r"Operational Review for (.+) for (\w+ \d{4})$", title)
scope, month = (tm.group(1), tm.group(2)) if tm else (title, "")

# split into sections at h2
sections, cur = [], None
for b in blocks:
    if b[0] == "h1":
        continue
    if b[0] == "h2":
        cur = {"title": b[1], "blocks": []}
        sections.append(cur)
    elif cur is not None:
        cur["blocks"].append(b)

STATE = {"on track": ("good", "On track"), "watch": ("watch", "Watch"), "needs review": ("bad", "Needs review")}
TEAM_END = "team commitment before next review"
by_team_idx = next((i for i, s in enumerate(sections) if s["title"].lower() == "by team"), None)
commit_idx = next((i for i, s in enumerate(sections) if s["title"].lower() == TEAM_END), len(sections))
team_secs = sections[by_team_idx + 1:commit_idx] if by_team_idx is not None else []


def render_blocks(bs, team=False):
    out = []
    for k, v in bs:
        if k == "h3":
            if v.lower() == "key numbers":
                out.append("")  # handled by the table that follows
            else:
                out.append("<h3>%s</h3>" % inline(v))
        elif k == "table":
            first = [x.lower() for x in v[0]]
            if first and first[0] == "sevs" and len(v) == 2:
                out.append(strip(v, small=team))
            else:
                out.append(table(v))
        elif k == "p":
            if v.lower() in ("none.", "nothing needs attention.") or re.match(r"^No .*\.$", v):
                out.append('<p class="dim empty">%s</p>' % inline(v))
            elif team and v.startswith("**Manager:**"):
                out.append('<p class="tag">%s</p>' % inline(v))
            else:
                out.append("<p>%s</p>" % inline(v))
        elif k == "ul":
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % inline(x) for x in v))
        elif k == "hr":
            out.append("<hr>")
    return "\n".join(out)


body = []
nav = []
for s in sections[:by_team_idx] if by_team_idx is not None else sections[:0]:
    sid = slug(s["title"])
    nav.append((sid, "Summary" if "executive" in s["title"].lower() else s["title"]))
    body.append('<section id="%s"><h2>%s</h2>\n%s</section>' % (sid, inline(s["title"]), render_blocks(s["blocks"])))

if by_team_idx is not None:
    bt = sections[by_team_idx]
    # team cards from each team section
    cards = []
    for t in team_secs:
        txt = " ".join(b[1] for b in t["blocks"] if b[0] == "p" and "**Manager:**" in b[1])
        mgr = re.search(r"@([A-Z][a-z]+(?: [A-Z][a-z]+)+)", txt)
        st = re.search(r"\*\*Status:\*\*\s*([A-Za-z ]+)", txt)
        cls, label = STATE.get((st.group(1).strip().lower() if st else ""), ("good", "On track"))
        t["state"] = cls
        t["label"] = label
        cards.append('<a class="tcard %s" href="#%s"><span class="tname">%s</span><span class="tmgr">%s</span>%s</a>'
                     % (cls, slug(t["title"]), e(t["title"]), e(mgr.group(1) if mgr else ""), '<span class="pill %s">%s</span>' % ({"good": "ok", "watch": "warn", "bad": "bad"}[cls], label)))
    nav.append(("by-team", "By team"))
    body.append('<section id="by-team"><h2>By team</h2>\n<div class="tcards">%s</div>\n%s</section>' % ("".join(cards), render_blocks(bt["blocks"])))
    for t in team_secs:
        sid = slug(t["title"])
        nav.append((sid, t["title"]))
        body.append('<section id="%s" class="team %s"><header class="th"><h2>%s</h2><span class="pill %s">%s</span></header>\n%s</section>'
                    % (sid, t["state"], e(t["title"]), {"good": "ok", "watch": "warn", "bad": "bad"}[t["state"]], t["label"], render_blocks(t["blocks"], team=True)))

for s in sections[commit_idx:]:
    sid = slug(s["title"])
    label = "Open questions" if "open questions" in s["title"].lower() else ("Commitment" if "commitment" in s["title"].lower() else s["title"])
    nav.append((sid, label))
    body.append('<section id="%s"><h2>%s</h2>\n%s</section>' % (sid, inline(s["title"]), render_blocks(s["blocks"])))

nav_html = "".join('<a href="#%s">%s</a>' % (a, e(b)) for a, b in nav)
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(month)} Ops Review</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Space+Grotesk:wght@500;600&display=swap">
<style>
{css}
</style></head><body>
<header class="top"><div class="wrap"><p class="kicker">Operational Review · {e(month)}</p><h1>{e(scope)}</h1></div></header>
<nav class="wrap jump" aria-label="Sections">{nav_html}</nav>
<main class="wrap">
{chr(10).join(body)}
</main></body></html>
'''
open(out_path, "w", encoding="utf-8").write(page)
print("bytes:", len(page), "| teams:", len(team_secs))
