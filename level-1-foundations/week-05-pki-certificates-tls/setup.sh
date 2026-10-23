#!/usr/bin/env bash
# Week 5 one-time setup, run INSIDE the throwaway Ubuntu container.
set -e
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq openssl xxd nmap ca-certificates >/dev/null
id alice >/dev/null 2>&1 || useradd -m -s /bin/bash alice
echo "PKI tools ready (openssl, xxd, nmap). Reset: exit + re-run start-lab.sh."
