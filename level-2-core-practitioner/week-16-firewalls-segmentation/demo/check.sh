#!/usr/bin/env bash
# Who can reach what? Prints a small matrix. Usage: sudo bash check.sh
try(){ if ip netns exec $1 curl -s -m 2 -o /dev/null http://$2:$3/; then echo "OPEN   "; else echo "blocked"; fi; }
printf '%-18s %-8s %-8s\n' "FROM -> TO" "srv:80" "srv:22"
for s in user mgmt; do printf '%-18s %-8s %-8s\n' "$s -> server" "$(try cf16-$s 10.16.20.5 80)" "$(try cf16-$s 10.16.20.5 22)"; done
printf '%-18s %s\n' "server -> user" "$(ip netns exec cf16-srv ping -c1 -W1 10.16.10.5 >/dev/null 2>&1 && echo 'OPEN (ping)' || echo 'blocked (ping)')"
