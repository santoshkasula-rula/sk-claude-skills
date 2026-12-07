#!/usr/bin/env bash
# Convert the monthly ops review markdown into a .docx with pandoc.
# Usage: md-to-docx.sh <input.md> <output.docx>
set -euo pipefail
if [ "$#" -ne 2 ]; then echo "usage: md-to-docx.sh <input.md> <output.docx>" >&2; exit 2; fi
in="$1"; out="$2"
command -v pandoc >/dev/null 2>&1 || { echo '{"status":"error","reason":"pandoc_missing","hint":"brew install pandoc"}' >&2; exit 3; }
[ -f "$in" ] || { echo "{\"status\":\"error\",\"reason\":\"input_not_found\"}" >&2; exit 4; }
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ref="$here/../reference.docx"
args=(-f gfm -t docx -o "$out" --toc --toc-depth=2)
[ -f "$ref" ] && args+=(--reference-doc "$ref")
pandoc "${args[@]}" "$in"
# Sanity check: a .docx is a zip with word/document.xml
listing="$(unzip -l "$out" 2>/dev/null || true)"
case "$listing" in *word/document.xml*) ;; *) echo '{"status":"error","reason":"bad_docx"}' >&2; exit 5;; esac
echo "{\"status\":\"ok\",\"path\":\"$out\"}"
