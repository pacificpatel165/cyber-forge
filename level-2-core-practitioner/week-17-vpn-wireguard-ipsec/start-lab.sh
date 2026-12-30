#!/usr/bin/env bash
# start-lab.sh: disposable sandbox for Week 17 (two-site VPN practice network).
# It needs extra rights to create network namespaces inside the container, so it runs --privileged.
# Run it only with this repo's own scripts. The container is removed on exit.
# Usage:  cd <this week's folder> && bash start-lab.sh
set -euo pipefail
IMAGE="${LAB_IMAGE:-ubuntu:24.04}"
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"
PROJECT="${LAB_PROJECT:-cyber-forge}"
if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi
echo "Inside the container:  bash /lab/setup.sh"
echo "Then:                  cd /lab/demo && bash vpn_lab.sh up && bash vpn_lab.sh wireguard"
exec docker run -it --rm --privileged --name "${LAB_NAME:-cf-$SERVICE}" \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
