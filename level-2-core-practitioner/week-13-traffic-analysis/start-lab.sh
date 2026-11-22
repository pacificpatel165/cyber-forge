#!/usr/bin/env bash
# start-lab.sh — spin up a DISPOSABLE capture sandbox for Week 13.
#
# The "no VMs yet" fast path: a `--rm` container with capture tools and a few
# services on 127.0.0.1, so you can sniff a live scan without touching your
# real WSL system. Type `exit` and it's gone. Run again to start fresh.
#
# The preferred setup for this week is Kali capturing the host-only wire
# (eth1) between .10 and the targets. Use this container if the VMs aren't up.
#
# Needs NET_RAW/NET_ADMIN so tcpdump can capture inside the container.
#
# Usage:  cd <this week's folder> && bash start-lab.sh
# Override image:  LAB_IMAGE=ubuntu:22.04 bash start-lab.sh
set -euo pipefail

IMAGE="${LAB_IMAGE:-ubuntu:24.04}"
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"            # week-13-traffic-analysis
PROJECT="${LAB_PROJECT:-cyber-forge}"
NAME="${LAB_NAME:-cf-$SERVICE}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi

echo "== Disposable capture sandbox =="
echo "  group : $PROJECT / $SERVICE   (grouped in Docker Desktop)"
echo "  name  : $NAME   (auto-removed on exit)"
echo "  image : $IMAGE"
echo "  files : this week's folder is mounted READ-ONLY at /lab"
echo
echo "  Inside the container, start with:"
echo "      bash /lab/setup.sh          # capture tools + target services"
echo "      tshark -r /lab/demo/samples/traffic.pcap | head   # or capture live (see 02-lab.md)"
echo "  then follow 02-lab.md. Type 'exit' when done to destroy the box."
echo

exec docker run -it --rm --name "$NAME" \
  --cap-add=NET_RAW --cap-add=NET_ADMIN \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
