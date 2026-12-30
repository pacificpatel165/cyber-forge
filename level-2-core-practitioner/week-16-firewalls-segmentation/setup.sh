#!/usr/bin/env bash
# setup.sh: run INSIDE the disposable container (see start-lab.sh).
set -e
echo "== installing tools for the firewall practice network =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq nftables iptables conntrack iproute2 curl python3 iputils-ping nmap procps >/dev/null
echo
echo "Ready. Try:"
echo "  cd /lab/demo && bash zones_lab.sh up && bash check.sh"
echo "Inside this container you are root, so leave out 'sudo'."
