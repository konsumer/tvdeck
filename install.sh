#!/bin/bash
# curl -sSfL https://raw.githubusercontent.com/konsumer/tvdeck/main/install.sh | bash
set -euo pipefail
REPO=${TVDECK_REPO:-konsumer/tvdeck}
ROOT=${TVDECK_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/tvdeck}

say() { printf '\033[1;36m::\033[0m %s\n' "$*"; }
die() { printf '\033[1;31merror:\033[0m %s\n' "$*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || die "run this as your normal user, not root"

say "installing to $ROOT/bin"
mkdir -p "$ROOT/bin"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
curl -fSL --progress-bar -o "$tmp/tvdeck.tar.gz" \
  "https://github.com/$REPO/releases/download/latest/tvdeck.tar.gz" \
  || die "could not download tvdeck"
tar -C "$ROOT/bin" -xzf "$tmp/tvdeck.tar.gz"
chmod +x "$ROOT/bin/tvdeck" "$ROOT/bin/tvdeck-shortcuts"

say "checking the browser"
"$ROOT/bin/tvdeck" doctor || true
cat <<EOF

Installed. Next:
  $ROOT/bin/tvdeck shortcuts sync     # add Steam entries, then restart Steam
EOF
