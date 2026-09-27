# Week 1: Build and isolate the lab — Theory

> Time: ~45 min. Read once, then skim the summary before the lab.

## Why this matters
Before you attack or defend anything, you need a place where mistakes are free. A security lab is a set of machines you fully control, cut off from any network you care about, so that malware, scans, and exploits can't escape and nothing you do is illegal. Getting isolation right on day one is itself a security lesson: it's the same reasoning as putting management interfaces on an out-of-band network, or keeping a device's control plane away from its data plane. If you wouldn't expose a router's NETCONF port to the internet, you won't expose a deliberately vulnerable VM to your home LAN.

## Core concepts

**Isolation models (VM networking).** The three modes you'll use map cleanly to network design:
- **NAT** — the VM can reach out (updates, package installs) but nothing can reach in. Like a device behind a CGNAT with no port-forward.
- **Host-only** — the VMs talk to each other and to your host, but not to the outside world. This is your attack network. Like a lab VLAN with no uplink.
- **Bridged** — the VM sits directly on your real LAN with its own IP. **Avoid this for targets** — a vulnerable box on bridged networking is exposed to your whole home network.

**Snapshots.** A saved point-in-time state of a VM. You attack, you break the box, you revert in seconds. Non-negotiable for a lab: every lab session starts with a fresh snapshot.

**Attacker + target.** The minimal lab is two machines: **Kali** (your toolkit — Nmap, Wireshark, Burp, Metasploit) and a **target** (Ubuntu, later Metasploitable and Windows). They share a host-only network and nothing else.

**Packet capture.** `tcpdump` and Wireshark let you see the actual bytes on the wire. This is the single most valuable habit you can build — you already read protocols for a living, so this is where your telecom background pays off immediately.

## Networking / telecom analogy
A host-only network is a lab VLAN with no trunk to the outside. NAT is your device reaching a management server through a firewall that permits egress but denies ingress. Snapshots are config rollback (`confirmed-commit` in NETCONF) — you make a risky change knowing you can revert. You've done all of this at the device level; here you're doing it at the host level.

## Key terms
| Term | Meaning |
| --- | --- |
| Hypervisor | Software that runs VMs (VirtualBox, or WSL2's lightweight VM) |
| Host-only network | Isolated virtual network: VMs + host only, no internet |
| Snapshot | Saved VM state you can revert to |
| Guest / host | Guest = the VM; host = your physical machine |
| Attack box / target | The machine you attack from / the machine you attack |

## Summary
- A lab is machines you control, isolated so mistakes are free and legal.
- Use **host-only** for the attack network, **NAT** only when a VM needs updates.
- **Never** put a vulnerable target on bridged networking.
- Snapshot before every session; revert after.
- Learn to read packets from day one — it's your fastest win.
