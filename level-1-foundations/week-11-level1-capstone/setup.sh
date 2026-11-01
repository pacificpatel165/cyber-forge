#!/usr/bin/env bash
# Week 11 setup.
# NOTE: the capstone hardens your REAL, PERSISTENT Ubuntu VM (the one from Week 1) —
# not a disposable container, because hardening changes must survive. This container
# is only here to PREVIEW the audit script's output format.
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq iproute2 >/dev/null
echo "Capstone helper ready:"
echo "  audit : demo/harden_audit.sh — READ-ONLY, scores 10 hardening domains"
echo
echo "Preview it here (many checks WARN/FAIL in a container — that's expected):"
echo "    bash /lab/demo/harden_audit.sh"
echo
echo "The real capstone runs on your Ubuntu VM:"
echo "    scp demo/harden_audit.sh you@your-vm:  &&  ssh you@your-vm 'sudo bash harden_audit.sh'"
echo "    then follow 02-lab.md domain by domain, re-running the audit after each fix."
