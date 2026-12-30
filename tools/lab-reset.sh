#!/usr/bin/env bash
# lab-reset.sh: find (and remove) leftovers from any cyber-forge week before you start a new one.
#   bash tools/lab-reset.sh          list only, changes nothing
#   bash tools/lab-reset.sh --yes    remove what was listed (asks for sudo when needed)
# It only touches things the course itself creates. It never deletes Docker images, your files,
# firewall or SSH settings, or VM snapshots.
set -uo pipefail
DO=0; [ "${1:-}" = "--yes" ] && DO=1
found=0
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
item(){ found=$((found+1)); echo "  - $1"; }
act(){ [ "$DO" = 1 ] && "$@" >/dev/null 2>&1; return 0; }
have(){ command -v "$1" >/dev/null 2>&1; }

echo "== Docker containers and networks (Weeks 1-22) =="
if have docker && docker info >/dev/null 2>&1; then
  ids=$( { docker ps -aq --filter label=com.docker.compose.project=cyber-forge; docker ps -aq --filter 'name=^cf-(kali|target|linux)$'; } | sort -u)
  for i in $ids; do item "container $(docker inspect -f '{{.Name}}' "$i" | tr -d /)"; act docker rm -f "$i"; done
  for n in cf-lab-net cf-lab-airgap; do
    docker network inspect "$n" >/dev/null 2>&1 && { item "network $n"; act docker network rm "$n"; }
  done
else
  echo "  (Docker not running: skipped)"
fi

echo "== Practice servers and attack tools still running =="
for pat in 'uvicorn app:app.*--port 80(1[89]|2[0-2])' 'mock_idp\.py' 'openssl s_server -accept 4443' 'http\.server (8000|9000)' \
           '(^|/)arpspoof ' '(^|/)bettercap ' '(^|/)dnsmasq .*cf-' ; do
  for p in $(pgrep -f -- "$pat" 2>/dev/null); do
    [ "$p" = "$$" ] && continue
    item "process $p: $(tr '\0' ' ' < /proc/$p/cmdline 2>/dev/null | cut -c1-90)"; act $SUDO kill "$p"
  done
done

echo "== Network namespaces (Weeks 16 and 17) =="
for n in $(ip netns list 2>/dev/null | awk '{print $1}' | grep -E '^cf1[67]-'); do
  item "namespace $n"
  if [ "$DO" = 1 ]; then for p in $($SUDO ip netns pids "$n" 2>/dev/null); do $SUDO kill "$p" 2>/dev/null; done; $SUDO ip netns del "$n"; fi
done
for d in /tmp/cf16 /tmp/cf17; do [ -e "$d" ] && { item "temporary folder $d"; act $SUDO rm -rf "$d"; }; done

echo "== Host changes from Weeks 9 and 11 =="
for u in auditest probe; do id "$u" >/dev/null 2>&1 && { item "test user $u"; act $SUDO userdel -r "$u"; }; done
if have auditctl; then
  for k in identity nacm-change root-cmd; do
    if $SUDO -n auditctl -l 2>/dev/null | grep -q -- "$k"; then item "audit rules with key $k"; act $SUDO auditctl -D -k "$k"; fi
  done
fi

echo
if [ "$found" = 0 ]; then echo "Clean: nothing left over on this machine."
elif [ "$DO" = 1 ]; then echo "Removed. Run again without --yes to confirm."
else echo "$found item(s) found. Nothing changed. To remove them:  bash tools/lab-reset.sh --yes"; fi
echo "VMs are not checked from here: restore their clean snapshot (see level-2-core-practitioner/LEVEL-2-LAB-SETUP.md)."
