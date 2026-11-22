#!/usr/bin/env bash
# setup.sh — run INSIDE the disposable container (see start-lab.sh).
#
# Installs Nmap and a few real services on 127.0.0.1 so you have a self-
# contained target to scan when your VM lab isn't up. Nothing here touches
# your real WSL host — it all lives in the --rm container and vanishes on exit.
#
# After this finishes:  nmap -sV 127.0.0.1   (see 02-lab.md, Part A)
set -e

echo "== installing nmap + target services ( nmap, nginx, sshd, python3 ) =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq nmap nginx-light openssh-server python3 >/dev/null

echo "== starting services on 127.0.0.1 =="

# nginx on :80 — the container has no IPv6, so drop the 'listen [::]:80' lines
# (this is the exact 'Address family not supported' error you'd hit otherwise)
sed -i '/listen \[::\]/d' /etc/nginx/sites-enabled/default 2>/dev/null || true
mkdir -p /var/log/nginx /var/lib/nginx/body
nginx || echo "  (nginx may already be running)"

# sshd on :22 — needs its privilege-separation dir and a host key
mkdir -p /run/sshd
ssh-keygen -A >/dev/null 2>&1 || true
/usr/sbin/sshd || echo "  (sshd may already be running)"

# a second web service on :8000, bound to ALL interfaces on purpose
# (so you can see it from a scan — and later bind it to localhost in Part D)
python3 -m http.server 8000 >/dev/null 2>&1 &

sleep 2
echo
echo "== listening TCP ports (your scan targets) =="
ss -tlnH 2>/dev/null | awk '{print "   "$4}' | grep -E ':(22|80|8000)$' || true
echo
echo "Ready. Now scan this box:"
echo "    nmap -sV 127.0.0.1           # version detection"
echo "    nmap -sC -sV 127.0.0.1       # + default NSE scripts"
echo "    cp -r /lab/demo ~/demo       # the parser is in ~/demo/parse_nmap.py"
echo "Type 'exit' when done — the whole container is destroyed."
