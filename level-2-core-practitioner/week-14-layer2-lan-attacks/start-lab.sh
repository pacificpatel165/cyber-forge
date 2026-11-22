#!/usr/bin/env bash
# start-lab.sh — DISPOSABLE Layer-2 sandbox for Week 14.
#
# IMPORTANT: the real ARP-spoof / DHCP attacks need the VM lab (Kali + .20 + .30
# on the shared host-only wire) — a single container can't man-in-the-middle
# separate hosts. This box is for inspecting the attack packets (craft_arp.py)
# and running the detector on the provided capture (arp_monitor.py).
#
# Everything is in a `--rm` container; type `exit` and it's gone.
#
# Usage:  cd <this week's folder> && bash start-lab.sh
set -euo pipefail

IMAGE="${LAB_IMAGE:-ubuntu:24.04}"
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"            # week-14-layer2-lan-attacks
PROJECT="${LAB_PROJECT:-cyber-forge}"
NAME="${LAB_NAME:-cf-$SERVICE}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi

echo "== Disposable Layer-2 sandbox (packet inspection + detection) =="
echo "  group : $PROJECT / $SERVICE"
echo "  name  : $NAME   (auto-removed on exit)"
echo "  image : $IMAGE   | files mounted READ-ONLY at /lab"
echo
echo "  Inside the container:"
echo "      bash /lab/setup.sh                              # scapy + tooling"
echo "      python3 /lab/demo/craft_arp.py                  # SEE the forged ARP + DHCP packets"
echo "      python3 /lab/demo/arp_monitor.py /lab/demo/samples/arp-spoof.pcap   # detect a spoof"
echo "  The LIVE MITM runs on your VM lab (02-lab.md) — LEGAL: your lab only."
echo

exec docker run -it --rm --name "$NAME" \
  --cap-add=NET_RAW --cap-add=NET_ADMIN \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
