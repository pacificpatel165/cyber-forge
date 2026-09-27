# Week 1: Build and isolate the lab — Questions

Answer without looking first, then check the key.

## Basic (recall + understanding)
1. Name the three VM/container network modes and, in one line each, what they allow.
2. Why should a deliberately vulnerable target never be on a bridged network?
3. What is a snapshot and when in a lab session do you take and revert one?

## Mid (apply + analyse — scenario based)
1. You need your Kali box to download tools from the internet, but the target must stay unreachable from your home LAN. How do you configure networking for each machine?
2. Watching a capture, you see: SYN → SYN/ACK → ACK on port 22, and SYN → RST on port 23. What is each result telling you about those ports?
3. A colleague says "I'll just test this exploit against a spare Raspberry Pi on my home Wi-Fi." What's the risk, and what would you suggest instead?

## Advanced (design + evaluate — architect level)
1. You're asked to design an isolated lab for a team of five, where testers must never be able to reach production or the corporate LAN, but must share target VMs. Sketch the network segmentation and the one control you'd consider most important.
2. Compare a TCP connect scan (`-sT`) with a SYN scan (`-sS`) from a *detection* standpoint: what does each leave in the target's logs and on the wire, and which is easier to catch and why?

---
## Answer key
<details><summary>Show answers</summary>

**Basic**
1. **NAT** — VM reaches out, nothing reaches in. **Host-only** — VMs + host talk to each other, no internet. **Bridged** — VM sits on the real LAN with its own IP.
2. Bridged puts the vulnerable box directly on your real network, reachable by every device there (and anything that has compromised one) — the exact exposure a lab is meant to prevent.
3. A saved point-in-time VM state. Take one at the start of each session (or before a risky step); revert at the end or whenever the box is broken.

**Mid**
1. Give Kali NAT (or a second NAT adapter) for internet plus host-only for the attack network; give the target host-only *only*. The target can be attacked by Kali but has no path to the LAN or internet.
2. Port 22 completed the three-way handshake → **open**, and something is listening (SSH). Port 23 answered SYN with RST → **closed**, nothing listening. (No reply at all would suggest filtered/firewalled.)
3. The Pi is on the same LAN as everything else he owns; a working exploit or worm can spread, and scanning/attacking shared infrastructure may be against ISP terms. Suggest an isolated host-only lab (VMs or containers) with snapshots instead.

**Advanced**
1. A dedicated lab segment (VLAN or virtual network) with **no route** to production or corporate — enforced at the gateway/firewall, default-deny egress. Shared target VMs live inside that segment; testers connect only into it (e.g., via a jump host). The single most important control: the egress boundary that guarantees the lab can't reach anything it shouldn't — isolation is the property the whole lab depends on.
2. A **connect scan** completes the handshake, so it tends to be logged by the application/service (e.g., an accepted-then-dropped connection in service logs) and is trivially visible as full sessions on the wire. A **SYN scan** never completes the handshake (RST after SYN/ACK), so it often leaves less in application logs — but on the wire the pattern (many SYNs, RSTs, no data) is still detectable by network monitoring/IDS. Connect scans are generally easier for a host to log; SYN scans are caught more at the network layer. Either way, *volume to many ports from one source in a short time* is the giveaway.

</details>
