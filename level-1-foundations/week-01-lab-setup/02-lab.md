# Week 1: Build and isolate the lab — Lab

> Time: Tue 45 min (basic) → Wed 60 min (intermediate) → Thu 60–75 min (advanced + detect/fix). Run on your own machines only.

## Goal
Stand up an isolated attacker + target lab, prove the isolation, and capture your first packets.

You already run WSL2 + Ubuntu + Docker. We'll use that plus containers so you don't need heavy VMs on day one. VirtualBox VMs come in Level 3 for Windows.

---

## Part A — Basic (Tue): containers on an isolated network

```bash
# 1. Create an isolated Docker network (no direct internet exposure of published ports)
docker network create --driver bridge cf-lab

# 2. Start a target: a simple Ubuntu box with SSH
docker run -d --name cf-target --network cf-lab \
  -e ROOT_PASS=labpass instrumentisto/ssh || \
  docker run -d --name cf-target --network cf-lab ubuntu:22.04 sleep infinity

# 3. Start Kali as your attack box on the same network
docker run -dit --name cf-kali --network cf-lab kalilinux/kali-rolling bash

# 4. Install core tools inside Kali (first run only)
docker exec -it cf-kali bash -c "apt update && apt install -y nmap tcpdump iproute2 dnsutils curl"
```

### What to observe
```bash
# From Kali, find the target and confirm they can reach each other
docker exec -it cf-kali bash -c "ip addr; ping -c2 cf-target; nmap -sn cf-lab 2>/dev/null || nmap -sn 172.18.0.0/16"
```
You should see both containers on the same subnet and the target responding. That's your attack network.

---

## Part B — Intermediate (Wed): prove isolation + your first capture

```bash
# Confirm the target has no published ports to your host / LAN
docker port cf-target        # should print nothing

# Start a capture on Kali, then scan the target from another shell
docker exec -it cf-kali bash -c "tcpdump -i eth0 -w /tmp/scan.pcap host cf-target &" 
docker exec -it cf-kali bash -c "nmap -sT -p 1-1000 cf-target"
docker exec -it cf-kali bash -c "pkill tcpdump; ls -l /tmp/scan.pcap"
```

### What to observe
- `docker port` printing nothing = the target is not reachable from your LAN. Good.
- Open the capture and look at the TCP handshakes the scan produced:
```bash
docker exec -it cf-kali bash -c "apt install -y tshark && tshark -r /tmp/scan.pcap -c 20"
```
You'll see SYN → SYN/ACK on open ports and SYN → RST on closed ones. This is a TCP connect scan. You know TCP state machines cold — now you're watching a scanner drive them.

---

## Part C — Advanced (Thu): a second scan type + read the difference

```bash
# SYN (half-open) scan vs connect scan — run both, capture both
docker exec -it cf-kali bash -c "tcpdump -i eth0 -w /tmp/syn.pcap host cf-target & nmap -sS -p 1-1000 cf-target; pkill tcpdump"
```
Compare `/tmp/scan.pcap` (`-sT`) with `/tmp/syn.pcap` (`-sS`) in tshark. In the SYN scan, the scanner sends RST instead of completing the handshake on open ports. Write down *why* that's stealthier and *what a defender would see differently*.

---

## Part D — Detect & fix (Fri)

**Detect:** a burst of connections to many ports from one source in a short window is a port scan. On the target:
```bash
docker exec -it cf-target bash -c "apt update && apt install -y tcpdump && timeout 30 tcpdump -nn -i eth0 'tcp[tcpflags] & tcp-syn != 0' | awk '{print \$3}' | sort | uniq -c | sort -rn | head"
```
Re-run a scan from Kali while that's capturing. Many SYNs from one IP to many ports = the signature.

**Fix / harden:** reduce the attack surface and rate-limit.
```bash
# On the target: only expose what you need, and drop rapid new connections
docker exec -it cf-target bash -c "apt install -y nftables 2>/dev/null; \
  nft add table inet filter 2>/dev/null; \
  echo 'Concept: default-deny inbound, allow established, rate-limit new SYNs'"
```
Write the reasoning in `notes.md`, not just the commands: *what* you'd allow, *why*, and how this maps to a firewall policy you'd design for a real management plane.

## Cleanup
```bash
docker rm -f cf-kali cf-target
docker network rm cf-lab
```
Nothing persists, which is the point — next week starts clean.
