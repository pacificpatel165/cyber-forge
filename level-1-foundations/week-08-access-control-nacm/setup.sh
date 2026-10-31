#!/usr/bin/env bash
# Week 8 one-time setup, run INSIDE the throwaway Ubuntu container.
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  python3 jq >/dev/null
# The demo users are just identities inside the NACM ruleset (strings), not OS
# accounts — but we create 'alice' so "an authenticated operator" feels real.
id alice >/dev/null 2>&1 || useradd -m -s /bin/bash alice
echo "Access-control tools ready:"
echo "  rbac/abac : python3 (stdlib only — rbac.py, abac.py in demo/)"
echo "  nacm      : python3 + a JSON ruleset (nacm_eval.py, nacm-ruleset.json)"
echo "  json      : jq (pretty-print / edit the NACM ruleset)"
echo
echo "Copy the demo helpers somewhere writable, then explore the ruleset:"
echo "    cp -r /lab/demo ~/demo && cd ~/demo"
echo "    jq . nacm-ruleset.json            # the NACM config you'll reason about"
echo "    python3 nacm_eval.py alice create /devices/r1/config"
