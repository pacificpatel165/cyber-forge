#!/usr/bin/env bash
# start-lab.sh: disposable Python sandbox for Week 24. Usage: cd <this week's folder> && bash start-lab.sh
set -euo pipefail
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"
command -v docker >/dev/null 2>&1 || { echo "docker not found. The scripts also run directly with python3." >&2; exit 1; }
exec docker run -it --rm --name "cf-$SERVICE" \
  --label com.docker.compose.project=cyber-forge --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" -w /lab python:3.12-slim bash
