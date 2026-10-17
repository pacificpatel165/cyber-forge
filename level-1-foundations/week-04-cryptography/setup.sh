#!/usr/bin/env bash
# Week 4 one-time setup, run INSIDE the throwaway Ubuntu container.
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssl xxd nmap ca-certificates tcpdump tshark >/dev/null
id alice >/dev/null 2>&1 || useradd -m -s /bin/bash alice
echo "crypto tools ready (openssl, xxd, nmap, tcpdump, tshark); user 'alice' created. Reset: exit + re-run start-lab.sh."
