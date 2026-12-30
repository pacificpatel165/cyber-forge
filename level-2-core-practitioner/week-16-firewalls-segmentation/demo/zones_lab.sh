#!/usr/bin/env bash
# Builds a tiny 4-network company inside ONE Linux box using network namespaces.
#   users 10.16.10.0/24 --+
#   mgmt  10.16.30.0/24 --+-- fw (router + firewall) -- servers 10.16.20.0/24 (web :80, admin :22)
# Usage: sudo bash zones_lab.sh up | down
set -euo pipefail
NS="cf16-fw cf16-user cf16-mgmt cf16-srv"
down(){ for n in $NS; do ip netns pids $n 2>/dev/null | xargs -r kill 2>/dev/null || true; ip netns del $n 2>/dev/null || true; done; }
[ "${1:-up}" = down ] && { down; echo "lab removed"; exit 0; }
down
for n in $NS; do ip netns add $n; ip -n $n link set lo up; done
link(){ # <host-ns> <fw-interface> <subnet-number> <host-last-octet>
  ip link add h0 netns $1 type veth peer name $2 netns cf16-fw
  ip -n $1 addr add 10.16.$3.$4/24 dev h0; ip -n $1 link set h0 up
  ip -n cf16-fw addr add 10.16.$3.1/24 dev $2; ip -n cf16-fw link set $2 up
  ip -n $1 route add default via 10.16.$3.1; }
link cf16-user users 10 5
link cf16-srv  servers 20 5
link cf16-mgmt mgmt 30 5
ip netns exec cf16-fw sysctl -qw net.ipv4.ip_forward=1
mkdir -p /tmp/cf16 && echo "intranet page" > /tmp/cf16/index.html
for port in 80 22; do (cd /tmp/cf16 && setsid ip netns exec cf16-srv python3 -m http.server $port >/dev/null 2>&1 &); done
sleep 1
echo "lab up: users .10.5, servers .20.5 (ports 80 and 22), mgmt .30.5, firewall .1 on each"
