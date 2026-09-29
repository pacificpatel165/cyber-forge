#!/usr/bin/env bash
# pull-latest.sh — extract the newest Claude tarball delivery into THIS WSL repo.
# Claude delivers a .tgz; the desktop app drops it in the Windows folder's
# "Claude outputs\" dir, which WSL reads via /mnt/c. This extracts it in place.
# One direction only — no whole-repo rsync back from Windows (that reverts changes).
set -euo pipefail

DROP="/mnt/c/MyWorkSpace/AI-Projects/Cyber-Forge/Claude outputs"
REPO="$HOME/MyWorkSpace/AI_Projects/Cyber-Forge"

TB="$(ls -t "$DROP"/*.tgz 2>/dev/null | head -1)"
[ -n "${TB:-}" ] || { echo "No .tgz found in: $DROP"; exit 1; }

echo "Extracting: $TB"
tar -xzf "$TB" -C "$REPO/"
echo "Done. Changed files:"
git -C "$REPO" status --short
echo
echo "Review, then:  git -C \"$REPO\" add -A && git -C \"$REPO\" commit -m \"...\" && git -C \"$REPO\" push"
