#!/usr/bin/env bash
# setup.sh: run INSIDE the disposable container (see start-lab.sh).
set -e
echo "== installing tools for the two-site VPN practice network =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq wireguard-tools wireguard-go iproute2 curl python3 iputils-ping tcpdump tshark procps >/dev/null
echo
echo "Ready. Try:"
echo "  cd /lab/demo && bash vpn_lab.sh up && bash vpn_lab.sh wireguard"
echo "Inside this container you are root, so leave out 'sudo'."
