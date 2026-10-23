#!/usr/bin/env bash
# start-lab.sh — spin up a DISPOSABLE lab container for this week.
#
# Everything happens inside a `--rm` Ubuntu container, so nothing you do
# touches your real WSL system. Cleanup is automatic: type `exit` and the
# whole container (users, files, installed packages, broken permissions)
# disappears. To start fresh, just run this script again.
#
# In Docker Desktop the container shows grouped under the "cyber-forge"
# project, with this week's folder name as the service — so lab boxes stay
# tidy and separate from anything else you run.
#
# Usage:  bash start-lab.sh          # from inside the week folder
# Override image/name:                LAB_IMAGE=ubuntu:24.04 bash start-lab.sh
set -euo pipefail

IMAGE="${LAB_IMAGE:-ubuntu:22.04}"
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE="$(basename "$WEEK_DIR")"            # e.g. week-03-linux-security-internals
PROJECT="${LAB_PROJECT:-cyber-forge}"        # the Docker Desktop group
NAME="${LAB_NAME:-cf-$SERVICE}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi

echo "== Disposable lab =="
echo "  group : $PROJECT / $SERVICE   (grouped together in Docker Desktop)"
echo "  name  : $NAME   (auto-removed on exit)"
echo "  image : $IMAGE"
echo "  files : this week's folder is mounted READ-ONLY at /lab"
echo
echo "  Inside the container, start with:"
echo "      bash /lab/setup.sh        # installs tools, creates user 'alice'"
echo "      cp -r /lab/demo ~/demo    # copy the demo code somewhere writable"
echo "  then follow 02-lab.md. Type 'exit' when done to destroy the box."
echo

exec docker run -it --rm --name "$NAME" \
  --label "com.docker.compose.project=$PROJECT" \
  --label "com.docker.compose.service=$SERVICE" \
  -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
