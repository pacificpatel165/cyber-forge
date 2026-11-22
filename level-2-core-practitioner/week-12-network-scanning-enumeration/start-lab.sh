#!/usr/bin/env bash
# start-lab.sh — spin up a DISPOSABLE scan target for Week 12.
#
# This is the "no VMs yet" fast path: everything runs inside a `--rm`
# container, so nothing touches your real WSL system. The container runs a
# few services on 127.0.0.1 that you then scan with Nmap. Cleanup is
# automatic: type `exit` and the whole box (services, packages, files)
# disappears. Run the script again to start fresh.
#
# The preferred target for this week is your Kali -> VM lab
# (192.168.56.20 / .30). Use this container only if the VMs aren't built yet.
#
# In Docker Desktop it shows under the "cyber-forge" project.
#
# Usage:  cd <this week's folder> && bash start-lab.sh
# Override image:  LAB_IMAGE=ubuntu:22.04 bash start-lab.sh
set -euo pipefail

IMAGE="${LAB_IMAGE:-ubuntu:24.04}"           # 24.04 -> modern OpenSSH/nginx banners
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"            # week-12-network-scanning-enumeration
PROJECT="${LAB_PROJECT:-cyber-forge}"
NAME="${LAB_NAME:-cf-$SERVICE}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi

echo "== Disposable scan target =="
echo "  group : $PROJECT / $SERVICE   (grouped in Docker Desktop)"
echo "  name  : $NAME   (auto-removed on exit)"
echo "  image : $IMAGE"
echo "  files : this week's folder is mounted READ-ONLY at /lab"
echo
echo "  Inside the container, start with:"
echo "      bash /lab/setup.sh          # installs nmap + target services on 127.0.0.1"
echo "      nmap -sV 127.0.0.1          # your first scan"
echo "  then follow 02-lab.md. Type 'exit' when done to destroy the box."
echo

exec docker run -it --rm --name "$NAME" \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
