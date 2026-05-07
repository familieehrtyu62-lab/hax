#!/usr/bin/env bash
set -euo pipefail
f="$1"
qdir="${HOME}/.local/share/sentinel/quarantine"
mkdir -p "$qdir"
chmod 700 "$qdir"
mv "$f" "$qdir/"
echo "Quarantined: $f"
