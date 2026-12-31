#!/bin/zsh
# shoot.sh in.svg|html out.png width height   (its own Chrome profile: leaves the user's browser alone)
P=$(mktemp -d "${TMPDIR:-/tmp}/bfchrome.XXXX"); "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --no-first-run --user-data-dir=$P --hide-scrollbars --allow-file-access-from-files --window-size=$3,$4 --screenshot=$2 file://$1 >/dev/null 2>&1; rm -rf $P
