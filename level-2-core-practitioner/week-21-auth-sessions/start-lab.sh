#!/usr/bin/env bash
# start-lab.sh: disposable sandbox for Week 21. No ports are published, so the weak app
# is reachable only from inside the container. The container is removed on exit.
# Usage:  cd <this week's folder> && bash start-lab.sh
set -euo pipefail
IMAGE="${LAB_IMAGE:-python:3.12-slim}"
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"
PROJECT="${LAB_PROJECT:-cyber-forge}"
if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi
echo "Inside the container:  bash /lab/setup.sh"
exec docker run -it --rm --name "${LAB_NAME:-cf-$SERVICE}" \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
