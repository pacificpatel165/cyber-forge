#!/usr/bin/env bash
# start-lab.sh — spin up a DISPOSABLE lab container for this week.
#
# Everything happens inside a `--rm` Ubuntu container, so nothing you do
# touches your real WSL system. Cleanup is automatic: type `exit` and the
# whole container (users, files, installed packages, broken permissions)
# disappears. To start fresh, just run this script again.
#
# Usage:  bash start-lab.sh          # from inside the week folder
# Override image/name if you like:    LAB_IMAGE=ubuntu:24.04 bash start-lab.sh
set -euo pipefail

IMAGE="${LAB_IMAGE:-ubuntu:22.04}"
# default container name = this week's folder name, so two weeks don't collide
WEEK_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NAME="${LAB_NAME:-cf-$(basename "$WEEK_DIR")}"

if ! command -v docker >/dev/null 2>&1; then
  echo "docker not found. Start Docker Desktop (WSL integration on) and retry." >&2
  exit 1
fi

echo "== Disposable lab =="
echo "  image : $IMAGE"
echo "  name  : $NAME   (auto-removed on exit)"
echo "  files : this week's folder is mounted READ-ONLY at /lab"
echo
echo "  Inside the container, start with:"
echo "      bash /lab/setup.sh        # installs tools, creates user 'alice'"
echo "      cp -r /lab/demo ~/demo    # copy the demo code somewhere writable"
echo "  then follow 02-lab.md. Type 'exit' when done to destroy the box."
echo

exec docker run -it --rm --name "$NAME" -v "$WEEK_DIR:/lab:ro" "$IMAGE" bash
