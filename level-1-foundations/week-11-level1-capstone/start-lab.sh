#!/usr/bin/env bash
# start-lab.sh — OPTIONAL for the capstone.
#
# Unlike earlier weeks, the Week-11 capstone hardens your REAL, PERSISTENT
# Ubuntu VM — a disposable container can't be meaningfully hardened because the
# changes vanish on exit. Use this container ONLY to preview the audit script's
# output format; do the actual hardening on your VM, following 02-lab.md.
#
# Usage:  bash start-lab.sh
set -euo pipefail

IMAGE="${LAB_IMAGE:-ubuntu:22.04}"
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"
PROJECT="${LAB_PROJECT:-cyber-forge}"
NAME="${LAB_NAME:-cf-$SERVICE}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi

echo "== Capstone preview container (optional) =="
echo "  The real capstone hardens your persistent Ubuntu VM, not this box."
echo "  Inside, preview the auditor:   bash /lab/setup.sh && bash /lab/demo/harden_audit.sh"
echo

exec docker run -it --rm --name "$NAME" \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
