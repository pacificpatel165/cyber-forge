#!/usr/bin/env bash
# Week 3 one-time setup, run INSIDE the throwaway Ubuntu container.
set -e
apt-get update -qq
apt-get install -y -qq libcap2-bin gcc strace lsof file sudo nano iputils-ping >/dev/null
id alice >/dev/null 2>&1 || useradd -m -s /bin/bash alice
echo "tools ready; user 'alice' created. Reset anytime by exiting and re-running 'docker run'."
