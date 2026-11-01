#!/usr/bin/env bash
# Week 10 one-time setup, run INSIDE the throwaway Ubuntu container.
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  nmap iproute2 python3 unzip jq >/dev/null
echo "Recon tools ready:"
echo "  active  : nmap (scan your OWN container) + surface_map.py (the defender's inside view)"
echo "  passive : python3 osint_parse.py (parse public artifacts) + unzip (document metadata)"
echo "  samples : demo/samples/ — job posting, crt.sh dump, DNS records, a leaked .docx"
echo
echo "ETHICS: every active scan in this lab targets 127.0.0.1 — your own box."
echo "        NEVER scan or enumerate a host you do not own or have written permission to test."
echo
echo "Copy the demo helpers, then start a couple of local 'targets' to scan:"
echo "    cp -r /lab/demo ~/demo && cd ~/demo"
echo "    python3 -m http.server 8000 &          # a target service on your own box"
echo "    nmap -sV -p 1-10000 127.0.0.1"
