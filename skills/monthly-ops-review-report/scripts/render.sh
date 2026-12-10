#!/usr/bin/env bash
# Render the team-based ops review markdown into other formats.
# Usage: render.sh <review.md> [html] [docx] [confluence]
#   html        -> <review>.html (standalone page)
#   docx        -> <review>.docx (pandoc)
#   confluence  -> <review>.confluence.xml (page body in storage format; publish it with the atlassian-cli skill)
# The markdown itself is always kept. With no formats, nothing is rendered.
set -euo pipefail
[ "$#" -ge 1 ] || { echo "usage: render.sh <review.md> [html] [docx] [confluence]" >&2; exit 2; }
md="$1"; shift
[ -f "$md" ] || { echo '{"status":"error","reason":"input_not_found"}' >&2; exit 4; }
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
base="${md%.md}"
for fmt in "$@"; do
  case "$fmt" in
    md) ;;
    html) python3 -I "$here/md-to-html.py" "$md" "$base.html" ;;
    docx) bash "$here/md-to-docx.sh" "$md" "$base.docx" ;;
    confluence) python3 -I "$here/md-to-confluence.py" "$md" "$base.confluence.xml" ;;
    *) echo "unknown format: $fmt (use md, html, docx or confluence)" >&2; exit 2 ;;
  esac
done
