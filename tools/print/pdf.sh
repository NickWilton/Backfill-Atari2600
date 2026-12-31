#!/bin/zsh
# pdf.sh in.html out.pdf
P=$(mktemp -d "${TMPDIR:-/tmp}/bfchrome.XXXX"); "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --no-first-run --user-data-dir=$P --no-pdf-header-footer --print-to-pdf=$2 file://$1 >/dev/null 2>&1; rm -rf $P
