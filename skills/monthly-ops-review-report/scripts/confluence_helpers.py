import re
from xml.sax.saxutils import escape

BAD, BAD_BG = "#a82820", "#fbe3e0"
WARN, WARN_BG, WARN_BORDER = "#7a4f00", "#fbeecf", "#c98a12"
OK, OK_BG = "#17693f", "#e0f2e8"
ACC, ACC_BG = "#2c5a8a", "#e6eef7"
HEAD_BG = "#eceff4"


MENTIONS = {
    "Rebecca Krone": "712020:9ba2cffc-ac10-4353-ad33-af81b40f86a6",
    "Anurag Chaudhry": "712020:ccc4d17a-9416-47f2-b63d-6c4339949e52",
    "Chris Gomes": "712020:6e45fc9a-a958-453a-9374-c1675eb5ccfd",
    "Santosh Kasula": "712020:a1da9075-da68-4338-a82b-3d085bca9dbe",
}
_MENTION_RE = re.compile(r"@(%s)" % "|".join(re.escape(n) for n in MENTIONS))


def txt(s):
    """escape plain text and turn @Name into a real Confluence user mention."""
    s = escape(s)
    return _MENTION_RE.sub(lambda m: '<ac:link><ri:user ri:account-id="%s" /></ac:link>' % MENTIONS[m.group(1)], s)


def inline(t):
    """markdown inline -> storage XML (bold, code, links, mentions, escaped text)."""
    t = t.replace("\\|", "|")
    out, pos = [], 0
    pat = re.compile(r"\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)")
    for m in pat.finditer(t):
        out.append(txt(t[pos:m.start()]))
        if m.group(1) is not None:
            out.append("<strong>%s</strong>" % inline(m.group(1)))
        elif m.group(2) is not None:
            out.append("<code>%s</code>" % escape(m.group(2)))
        else:
            out.append('<a href="%s">%s</a>' % (escape(m.group(4), {'"': "&quot;"}), escape(m.group(3))))
        pos = m.end()
    out.append(txt(t[pos:]))
    return "".join(out)


def status(title, colour):
    return ('<ac:structured-macro ac:name="status"><ac:parameter ac:name="colour">%s</ac:parameter>'
            '<ac:parameter ac:name="title">%s</ac:parameter></ac:structured-macro>' % (colour, escape(title)))


def span(text, color, bold=True):
    return '<span style="color: %s;">%s</span>' % (color, ("<strong>%s</strong>" % text) if bold else text)


def panel(title, body, border, title_bg, bg="#ffffff"):
    return ('<ac:structured-macro ac:name="panel">'
            '<ac:parameter ac:name="title">%s</ac:parameter>'
            '<ac:parameter ac:name="borderStyle">solid</ac:parameter>'
            '<ac:parameter ac:name="borderColor">%s</ac:parameter>'
            '<ac:parameter ac:name="borderWidth">1</ac:parameter>'
            '<ac:parameter ac:name="titleBGColor">%s</ac:parameter>'
            '<ac:parameter ac:name="bgColor">%s</ac:parameter>'
            '<ac:rich-text-body>%s</ac:rich-text-body></ac:structured-macro>'
            % (escape(title), border, title_bg, bg, body))


def cell(content, tag="td", bg=None):
    attr = ' data-highlight-colour="%s"' % bg if bg else ""
    return "<%s%s>%s</%s>" % (tag, attr, content, tag)


def table(headers, rows, row_bgs=None, widths=None):
    """headers: list of str; rows: list of list of ready-made XML strings; widths: px per column."""
    head = "<tr>%s</tr>" % "".join(cell("<strong>%s</strong>" % escape(h), "th", HEAD_BG) for h in headers)
    body = []
    for i, r in enumerate(rows):
        bg = row_bgs[i] if row_bgs else None
        body.append("<tr>%s</tr>" % "".join(cell(c, "td", bg) for c in r))
    cols = "<colgroup>%s</colgroup>" % "".join('<col style="width: %dpx;" />' % w for w in widths) if widths else ""
    return "<table>%s<tbody>%s%s</tbody></table>" % (cols, head, "".join(body))


def expand(title, body):
    return ('<ac:structured-macro ac:name="expand"><ac:parameter ac:name="title">%s</ac:parameter>'
            '<ac:rich-text-body>%s</ac:rich-text-body></ac:structured-macro>' % (escape(title), body))


def sentences(text):
    """split plain markdown text into sentences (keeps bold lead-ins together)."""
    text = re.sub(r"\s+", " ", text.strip())
    return [p for p in re.split(r"(?<=[.!?])\s+(?=[A-Z*@0-9])", text) if p]


def section(kind, cells):
    return ('<ac:layout-section ac:type="%s">%s</ac:layout-section>'
            % (kind, "".join("<ac:layout-cell>%s</ac:layout-cell>" % c for c in cells)))


def md_tables(text):
    """return list of tables; each is list of rows (list of cell strings), header excluded."""
    tables, cur = [], None
    for line in text.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if cells and all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                continue
            if cur is None:
                cur = []
                tables.append(cur)
            cur.append(cells)
        else:
            cur = None
    return tables


def md_section(md, heading):
    """text under a heading until the next heading of the same or higher level."""
    m = re.search(r"^(#+) %s\s*$" % re.escape(heading), md, flags=re.M)
    assert m, heading
    level = len(m.group(1))
    rest = md[m.end():]
    n = re.search(r"^#{1,%d} " % level, rest, flags=re.M)
    return rest[:n.start()] if n else rest
