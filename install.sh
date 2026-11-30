#!/usr/bin/env bash
# AIConnect for Figma - one-command bootstrap (macOS / Linux / Git Bash)
#
# After cloning: bash install.sh [--client auto|claude|cursor|workbuddy|generic]
# Straight from web: curl -fsSL https://raw.githubusercontent.com/rachelrownlrq-tech/figma-mcp-portable/main/install.sh | bash

set -e
REPO_URL="https://github.com/rachelrownlrq-tech/figma-mcp-portable"
BRANCH="main"
CLIENT="auto"
[ "$1" = "--client" ] && CLIENT="${2:-auto}"

echo "== AIConnect for Figma - bootstrap =="

PY=""
for c in python3 python py; do
  if command -v "$c" >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "ERROR: Python 3 not found. Install Python 3 first." >&2
  exit 1
fi
echo "Python: $PY"

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALLER="$HERE/install.py"
if [ ! -f "$INSTALLER" ]; then
  DEST="$HOME/figma-mcp-portable"
  echo "Downloading repo to $DEST ..."
  rm -rf "$DEST"
  TMP="$(mktemp -d)"
  curl -fsSL "$REPO_URL/archive/refs/heads/$BRANCH.zip" -o "$TMP/repo.zip"
  unzip -q "$TMP/repo.zip" -d "$TMP"
  EXTRACTED="$(find "$TMP" -maxdepth 1 -type d -name 'figma-mcp-portable-*' | head -1)"
  cp -R "$EXTRACTED" "$DEST"
  INSTALLER="$DEST/install.py"
fi

"$PY" "$INSTALLER" --client "$CLIENT"
