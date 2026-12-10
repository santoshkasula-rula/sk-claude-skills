"""Build a Confluence page body (storage format) from the team-based monthly ops review markdown.

Usage: md-to-confluence.py <review.md> <out.xml>

Layout: a title panel, four key-number boxes, then one single-column body: summary, key numbers,
a by-team table, one section per team (SEVs, open Jira action items, items with no ticket collapsed,
SLOs that need attention with hypotheses in panels), commitment, references and open questions.
Real mentions come from MENTIONS in confluence_helpers.py.
"""
import calendar, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from confluence_helpers import *

md = open(sys.argv[1], encoding="utf-8").read()
out_path = sys.argv[2]
HR = "<hr />"
MUTED = "rgb(88,99,116)"


def bullets(items):
    return "<ul>%s</ul>" % "".join("<li><p>%s</p></li>" % inline(i) for i in items)


def blocks(text):
    """paragraphs and bullet lists from a text chunk (tables and headings removed)."""
    out, para, items = [], [], []

    def flush():
        nonlocal para, items
        if para:
            out.append(("p", " ".join(para)))
        if items:
            out.append(("ul", items))
        para, items = [], []

    for l in text.splitlines():
        if not l.strip() or l.startswith(("|", "#")):
            flush()
        elif l.startswith("- "):
            if para:
                flush()
            items.append(l[2:])
        else:
            if items:
                flush()
            para.append(l.strip())
    flush()
    return out


def subsections(text):
    """{heading: text} for the ### headings inside a chunk, plus '' for the part before the first one."""
    parts = re.split(r"^### (.+)$", text, flags=re.M)
    d = {"": parts[0]}
    for i in range(1, len(parts), 2):
        d[parts[i].strip()] = parts[i + 1]
    return d


def lozenge(value):
    v = value.replace("**", "").strip()
    low = v.lower()
    table_ = [
        (r"breached", "BREACHED", "Red"), (r"warning", "WARNING", "Yellow"), (r"ok", "OK", "Green"),
        (r"to do", "TO DO", "Blue"), (r"on track", "ON TRACK", "Green"), (r"watch", "WATCH", "Yellow"),
        (r"needs review", "NEEDS REVIEW", "Red"), (r"sev-[12]", v.upper(), "Red"), (r"sev-3", v.upper(), "Yellow"),
        (r"sev-4", v.upper(), "Grey"), (r"auto-detected( \(monitor\))?", "AUTO-DETECTED", "Green"),
        (r"manual( \(.*\))?", "MANUAL", "Yellow"), (r"resolved.*", "RESOLVED", "Green"),
    ]
    for pat, title, colour in table_:
        if re.fullmatch(pat, low):
            extra = ""
            m = re.match(r"(resolved|manual)\s*(\(.*\))", v, flags=re.I)
            if m:
                extra = " " + escape(m.group(2))
            return status(title, colour) + extra
    return None


def cell_xml(v):
    return lozenge(v) or inline(v)


# ---------- parse ----------
title = re.search(r"^# Operational Review for (.+) for (\w+) (\d{4})", md, flags=re.M)
scope_name, month, year = title.group(1), title.group(2), int(title.group(3))
mnum = list(calendar.month_name).index(month)
last_day = calendar.monthrange(year, mnum)[1]
uptime_end = re.search(r"30 days ending ([A-Za-z]+ \d+)", md)
uptime_end = uptime_end.group(1) if uptime_end else ""

exec_md = md_section(md, "Executive Summary")
key_t = md_tables(exec_md)[0]
keys = dict(zip(key_t[0], key_t[1]))
by_team_t = md_tables(md_section(md, "By Team"))[0]

# team sections: between '## By Team' and '## Team Commitment...'
mid = md[md.index("\n## By Team"):md.index("\n## Team Commitment")]
chunks = re.split(r"^## (.+)$", mid, flags=re.M)
teams = []
for i in range(1, len(chunks), 2):
    name, text = chunks[i].strip(), chunks[i + 1]
    if name.lower() == "by team":
        continue
    teams.append((name, text))

# ---------- top ----------
scope = ("<p>%s. Incidents %s 1 to %d%s.</p>" % (escape(scope_name), month[:3], last_day,
                                                  ("; uptime is the 30 days ending %s" % uptime_end) if uptime_end else ""))
top = ('<ac:structured-macro ac:name="panel"><ac:parameter ac:name="containerLevel">panel_c1</ac:parameter>'
       '<ac:parameter ac:name="bgColor">#ffffff</ac:parameter><ac:rich-text-body><p><strong>Operational Review &#183; %s %d</strong></p>%s'
       '</ac:rich-text-body></ac:structured-macro>' % (month, year, scope))


def stat_box(num, label, color=None):
    big = ('<span style="color: %s;">%s</span>' % (color, escape(num))) if color else escape(num)
    body = '<h1><strong>%s</strong></h1><p><span style="color: %s;">%s</span></p>' % (big, MUTED, escape(label))
    return ('<ac:structured-macro ac:name="panel"><ac:parameter ac:name="borderStyle">solid</ac:parameter>'
            '<ac:parameter ac:name="borderColor">#dde1e8</ac:parameter><ac:parameter ac:name="borderWidth">1</ac:parameter>'
            '<ac:parameter ac:name="bgColor">#ffffff</ac:parameter><ac:rich-text-body>%s</ac:rich-text-body></ac:structured-macro>' % body)


def key(*names):
    for n in names:
        for k, v in keys.items():
            if k.lower().startswith(n.lower()):
                return v
    return "n/a"


below = key("SLOs below")
boxes = [
    stat_box(key("SEVs"), "SEV in %s" % month if key("SEVs") == "1" else "SEVs in %s" % month),
    stat_box(key("MTTR"), "time to Stable"),
    stat_box(key("Open action"), "open Jira action items"),
    stat_box(below, "SLOs below target", BAD if below.strip() not in ("0", "n/a") else None),
]

# ---------- summary ----------
exec_xml = "<h2>Summary</h2>"
for kind, v in blocks(exec_md.split("### Key numbers")[0]):
    if kind == "ul":
        exec_xml += bullets(v)
    else:
        s = sentences(v)
        if v.startswith("**Uptime.**") and len(s) > 3:
            exec_xml += "<p>%s</p>" % inline(" ".join(s[:2])) + expand("More detail", bullets(s[2:]))
        else:
            exec_xml += "<p>%s</p>" % inline(v)
exec_xml += "<h3>Key numbers</h3>" + table(key_t[0], [[cell_xml(c) for c in key_t[1]]])

# ---------- by team ----------
state_by_team = {}
for name, text in teams:
    m = re.search(r"\*\*Status:\*\*\s*([A-Za-z ]+)", text)
    state_by_team[name] = m.group(1).strip() if m else ""
rows = []
for r in by_team_t[1:]:
    nm = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", r[0]).replace("**", "")
    st = state_by_team.get(nm, "")
    rows.append([("<strong>%s</strong>" % escape(nm)) if nm.lower() == "all teams" else inline(nm), inline(r[1])] +
                [inline(c) for c in r[2:]] + [lozenge(st) if st else ""])
by_team_xml = (HR + "<h2>By team</h2>" + table(by_team_t[0] + ["Status"], rows)
               + "<p>%s</p>" % inline(next((p for k, p in blocks(md_section(md, "By Team")) if k == "p"), "")))

# ---------- team sections ----------
SLO_BG = {"breached": BAD_BG, "warning": WARN_BG}
team_xml = ""
for name, text in teams:
    subs = subsections(text)
    head = subs[""]
    mgr = re.search(r"\*\*Manager:\*\*[^\n]*", head).group(0)
    mgr = re.sub(r"\s*·\s*\*\*Status:\*\*.*$", "", mgr)
    stats = md_tables(head)[0]
    team_xml += HR + "<h2>%s &#160; %s</h2><p>%s</p>" % (escape(name), lozenge(state_by_team[name]) or "", inline(mgr))
    team_xml += table(stats[0], [[cell_xml(c) for c in stats[1]]])
    for h, t in subs.items():
        if not h:
            continue
        tabs, paras = md_tables(t), blocks(t)
        low = h.lower()
        team_xml += "<h3>%s</h3>" % escape(h)
        if low.endswith("sevs"):
            if tabs:
                team_xml += table(tabs[0][0], [[cell_xml(c) for c in r] for r in tabs[0][1:]])
            for k, v in paras:
                team_xml += "<p>%s</p>" % inline(v) if k == "p" else bullets(v)
        elif low.startswith("open action items"):
            if tabs:
                team_xml += table(tabs[0][0], [[cell_xml(c) for c in r] for r in tabs[0][1:]])
            for k, v in paras:
                team_xml += "<p>%s</p>" % inline(v) if k == "p" else bullets(v)
        elif low.startswith("action items with no jira"):
            if tabs and len(tabs[0]) > 1:
                n = len(tabs[0]) - 1
                team_xml += expand("%d %s with no Jira ticket (neither open nor closed)" % (n, "item" if n == 1 else "items"),
                                   table(tabs[0][0], [[inline(c) for c in r] for r in tabs[0][1:]]))
            else:
                team_xml += "<p>None.</p>"
        elif low.startswith("slos that need attention"):
            if not tabs:
                team_xml += "".join("<p>%s</p>" % inline(v) for k, v in paras if k == "p")
                continue
            t0 = tabs[0]
            body_rows, bgs = [], []
            for r in t0[1:]:
                stt = r[3].strip().lower()
                body_rows.append([inline(r[0]), span(escape(r[1]), BAD if stt == "breached" else WARN), escape(r[2]), lozenge(r[3])])
                bgs.append(SLO_BG.get(stt))
            team_xml += table(["SLO", "Uptime", "Target", "Status"], body_rows, bgs)
            for r in t0[1:]:
                notes = re.sub(r"\s*\|?\s*$", "", r[4])
                hyp = ""
                i = notes.find("Hypothesis (")
                if i >= 0:
                    notes, hyp = notes[:i].strip(), notes[i:]
                rv = re.match(r"^\*\*Review:[^*]+\*\*\s*", notes)
                review = rv.group(0).strip() if rv else ""
                facts = sentences(notes[rv.end():] if rv else notes)
                nm = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", r[0])
                link = re.search(r"\]\(([^)]+)\)", r[0]).group(1)
                head_s, more = facts[:2], facts[2:]
                team_xml += "<p><strong>%s</strong> &#160; %s</p><p>%s %s</p>" % (escape(nm), lozenge(r[3]) or "", inline(" ".join(head_s)), inline(review))
                if more:
                    team_xml += expand("Details", bullets(more) + '<p><a href="%s">Open this SLO in Datadog</a></p>' % escape(link))
                if hyp:
                    k, _, v = hyp.partition(":")
                    team_xml += panel(k.strip(), "<p>%s</p>" % inline(v.strip()), ACC, ACC_BG)
        else:
            for k, v in paras:
                team_xml += "<p>%s</p>" % inline(v) if k == "p" else bullets(v)

# ---------- commitment, references, open questions ----------
com_md = md_section(md, "Team Commitment Before Next Review")
prev_t, this_t = md_tables(com_md)[:2]
prev_note = prev_t[3][1] if len(prev_t) > 3 else ""
prev_xml = "<p><strong>Previous month:</strong> N/A. %s.</p>" % inline(prev_note.rstrip(".")) if prev_note else ""
this_rows = "".join("<tr>%s%s</tr>" % (cell("<strong>%s</strong>" % inline(r[0].replace("**", "")), "td", HEAD_BG),
                                       cell(inline(r[1]) if r[1] else "<p /><p />", "td")) for r in this_t[1:])
com_xml = (HR + "<h2>Team commitment before next review</h2>" + prev_xml
           + "<p><strong>This month</strong> (to be completed by EM)</p><table><tbody>%s</tbody></table>" % this_rows)
ref_md = md_section(md, "References")
ref_link = re.search(r"\[([^\]]+)\]\(([^)]+)\)", ref_md)
ref_xml = '<p>Datadog SLO dashboard: <a href="%s">%s</a>.</p>' % (escape(ref_link.group(2)), escape(ref_link.group(1))) if ref_link else ""
dec = md_section(md, "Decisions made without human input")
q = md_section(md, "Open questions")
dec_intro = [p for k, p in blocks(dec) if k == "p"]
dec_items = [i for k, v in blocks(dec) if k == "ul" for i in v]
q_items = [i for k, v in blocks(q) if k == "ul" for i in v]
open_xml = (HR + "<h2>Open questions</h2>" + (bullets(q_items) if q_items else "<p>None.</p>")
            + expand("Decisions made without human input", "".join("<p>%s</p>" % inline(p) for p in dec_intro) + bullets(dec_items))
            + ref_xml)

body = exec_xml + by_team_xml + team_xml + com_xml + open_xml
xml = "<ac:layout>%s</ac:layout>" % (section("single", [top]) + section("four_equal", boxes) + section("single", [body]))
open(out_path, "w", encoding="utf-8").write(xml)
print("bytes:", len(xml), "| expands:", xml.count('name="expand"'), "| teams:", len(teams), "| mentions:", xml.count("ri:user"))
