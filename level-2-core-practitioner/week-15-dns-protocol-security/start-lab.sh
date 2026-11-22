#!/usr/bin/env bash
# start-lab.sh — DISPOSABLE sandbox for Week 15.
#
# The SNMP leak + the DNS packet-crafting/detection run fully in here. The LIVE
# DNS spoof needs the VM lab (an on-path ARP MITM against a separate victim) —
# a single container can't man-in-the-middle another host (see 02-lab.md).
#
# Everything is in a `--rm` container; type `exit` and it's gone.
#
# Usage:  cd <this week's folder> && bash start-lab.sh
set -euo pipefail

IMAGE="${LAB_IMAGE:-ubuntu:24.04}"
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"            # week-15-dns-protocol-security
PROJECT="${LAB_PROJECT:-cyber-forge}"
NAME="${LAB_NAME:-cf-$SERVICE}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi

echo "== Disposable sandbox (SNMP leak + DNS packets) =="
echo "  group : $PROJECT / $SERVICE"
echo "  name  : $NAME   (auto-removed on exit)"
echo "  image : $IMAGE   | files mounted READ-ONLY at /lab"
echo
echo "  Inside the container:"
echo "      bash /lab/setup.sh                                 # snmpd(public) + dns/scapy tooling"
echo "      MIBS=ALL snmpwalk -v2c -c public 127.0.0.1 system  # the SNMP leak"
echo "      python3 /lab/demo/dns_monitor.py /lab/demo/samples/dns-spoof.pcap --resolver 192.168.56.1"
echo "  LIVE DNS spoof runs on your VM lab (02-lab.md) — LEGAL: your lab only."
echo

exec docker run -it --rm --name "$NAME" \
  --cap-add=NET_RAW --cap-add=NET_ADMIN \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
