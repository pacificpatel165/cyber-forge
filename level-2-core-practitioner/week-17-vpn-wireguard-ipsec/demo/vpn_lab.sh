#!/usr/bin/env bash
# Two sites joined by an untrusted link, inside ONE Linux box.
#   site A 203.0.113.1  <-- "the internet" -->  site B 203.0.113.2 (web page on :8000)
# Usage: sudo bash vpn_lab.sh up | wireguard | ipsec | down
set -euo pipefail
NS="cf17-a cf17-b"
down(){ for n in $NS; do ip netns pids $n 2>/dev/null | xargs -r kill 2>/dev/null || true; ip netns del $n 2>/dev/null || true; done; rm -rf /tmp/cf17; }
up(){
  down; mkdir -p /tmp/cf17; umask 077
  for n in $NS; do ip netns add $n; ip -n $n link set lo up; done
  ip link add wan0 netns cf17-a type veth peer name wan0 netns cf17-b
  ip -n cf17-a addr add 203.0.113.1/24 dev wan0; ip -n cf17-b addr add 203.0.113.2/24 dev wan0
  ip -n cf17-a link set wan0 up; ip -n cf17-b link set wan0 up
  echo "card=4111-DEMO secret=meet-at-noon" > /tmp/cf17/index.html
  (cd /tmp/cf17 && setsid ip netns exec cf17-b python3 -m http.server 8000 >/dev/null 2>&1 &)
  sleep 1; echo "lab up: A=203.0.113.1  B=203.0.113.2:8000"
}
wireguard(){
  cd /tmp/cf17; umask 077
  for s in a b; do wg genkey | tee $s.key | wg pubkey > $s.pub; done
  # interface names differ (wga, wgb) so a userspace fallback cannot clash
  for s in a b; do ip -n cf17-$s link add wg$s type wireguard 2>/dev/null || ip netns exec cf17-$s wireguard-go wg$s >/dev/null 2>&1; done
  ip netns exec cf17-a wg set wga private-key a.key listen-port 51820 peer "$(cat b.pub)" allowed-ips 10.17.0.2/32 endpoint 203.0.113.2:51820
  ip netns exec cf17-b wg set wgb private-key b.key listen-port 51820 peer "$(cat a.pub)" allowed-ips 10.17.0.1/32 endpoint 203.0.113.1:51820
  ip -n cf17-a addr add 10.17.0.1/24 dev wga; ip -n cf17-b addr add 10.17.0.2/24 dev wgb
  ip -n cf17-a link set wga up; ip -n cf17-b link set wgb up
  echo "tunnel up: A=10.17.0.1  B=10.17.0.2"
}
ipsec(){
  # Hand-set keys, to SEE ESP. Real IPsec negotiates keys with IKE (Internet Key Exchange) - never do this in production.
  local k1 k2; k1=0x$(od -An -N36 -tx1 /dev/urandom | tr -d ' \n'); k2=0x$(od -An -N36 -tx1 /dev/urandom | tr -d ' \n')
  for n in $NS; do
    ip -n $n xfrm state flush; ip -n $n xfrm policy flush
    ip -n $n xfrm state add src 203.0.113.1 dst 203.0.113.2 proto esp spi 0x100 mode transport aead 'rfc4106(gcm(aes))' $k1 128
    ip -n $n xfrm state add src 203.0.113.2 dst 203.0.113.1 proto esp spi 0x200 mode transport aead 'rfc4106(gcm(aes))' $k2 128
  done
  pol(){ ip -n $1 xfrm policy add src $2 dst $3 dir $4 tmpl src $2 dst $3 proto esp mode transport; }
  pol cf17-a 203.0.113.1 203.0.113.2 out; pol cf17-a 203.0.113.2 203.0.113.1 in
  pol cf17-b 203.0.113.2 203.0.113.1 out; pol cf17-b 203.0.113.1 203.0.113.2 in
  echo "IPsec ESP on between 203.0.113.1 and 203.0.113.2"
}
case "${1:-up}" in up) up;; wireguard) wireguard;; ipsec) ipsec;; down) down; echo "lab removed";; *) echo "use: up | wireguard | ipsec | down";; esac
