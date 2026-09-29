# Week 1: Build and isolate the lab — Deep dive

> Optional but recommended. This is the layer underneath the lab — read it once you've done Parts A–D.

## The mechanism underneath: how container isolation actually works
Docker doesn't use magic; it uses two Linux kernel features you can inspect directly.

- **Namespaces** wrap a process so it sees its *own* view of a resource. The **network namespace** gives each container its own interfaces, IPs and routing table; **PID**, **mount**, and **user** namespaces isolate processes, filesystem, and UIDs. This is the same primitive Kubernetes pods are built on — you'll attack and defend it in Level 4 (container escapes).
- **cgroups** cap how much CPU/memory a container can use (not a security boundary by itself, but part of the sandbox).

When two containers join one bridge network, the daemon creates a virtual switch on the host and a **veth pair** (a virtual cable) per container — one end inside the container as `eth0`, the other plugged into the bridge:

```
        host bridge  (br-xxxx  for cf-lab-net)
        ┌───────────────────────────────────────┐
        │   veth0 ├──────────┤ veth1             │   (each veth pair = one virtual cable)
        └────┬──────────────────────┬────────────┘
             │                      │
        eth0 │ (netns: cf-kali) eth0│ (netns: cf-target)
        ┌────┴─────┐           ┌────┴─────┐
        │  cf-kali │           │ cf-target│
        └──────────┘           └──────────┘
```

**Key security point:** containers share the **host kernel**. That makes container isolation *weaker* than a VM's hypervisor isolation — a kernel-level bug can cross the boundary. That single distinction (namespace isolation vs hypervisor isolation) is the whole reason VMs exist for the Windows/AD lab in Level 3, and the reason container escapes are a Level 4 topic.

**Why host-only has no uplink:** the virtual switch simply has no NAT rule or physical interface bound to it, so packets have nowhere to egress. `--internal` is Docker removing that egress rule for you. It's a switch with no trunk port — VLAN design you already know.

## Prove the theory to yourself (commands worth running)
```bash
# See the veth/bridge the daemon created on the host:
ip link | grep -E 'br-|veth'
# See a container's isolated routing table (its own network namespace):
docker exec cf-kali ip route
# Watch DNS resolve a container name to its lab IP:
docker exec cf-kali getent hosts cf-target
```
- `ip link` — list host interfaces; you'll see the `br-…` bridge and `veth…` ends.
- `ip route` (inside Kali) — the container's own routing table, separate from the host's.
- `getent hosts cf-target` — shows Docker's embedded DNS mapping the name to the lab IP.

## Curated links (spend 20–30 min, not hours)
- **Docker networking overview** — https://docs.docker.com/engine/network/ (bridge, host, `--internal`).
- **Linux namespaces** — `man 7 namespaces`, and the LWN primer: https://lwn.net/Articles/531114/
- **nmap scan types** (`-sT` vs `-sS` and more) — https://nmap.org/book/man-port-scanning-techniques.html
- **tcpdump filter syntax** (`tcp[tcpflags]`, `host`, `port`) — https://www.tcpdump.org/manpages/pcap-filter.7.html
- **TCP 3-way handshake refresher** (you know this, skim) — https://nmap.org/book/synscan.html
- **MITRE ATT&CK — tactics list** (skim now; used all course) — https://attack.mitre.org/tactics/enterprise/
- **Reconnaissance / Active Scanning (T1595)** — https://attack.mitre.org/techniques/T1595/ (this is the ATT&CK label for what you did today).

## AI/ML angle
Everything you'll build for ML-based defence starts with data you can capture in a lab like this. The `.pcap` files you generated are the raw material for **network anomaly detection**: flows get turned into features (bytes, packets, ports, inter-arrival timing) and a model learns "normal" so it can flag scans and exfiltration.

Concretely, later in the course you'll:
1. Capture **benign** traffic (normal ping/SSH) and **attack** traffic (your scans) here.
2. Turn each flow into features (e.g. with CICFlowMeter or a short Python script over the pcap).
3. Train a simple classifier and see it separate "scan" from "normal".

That is the seed of the AI layer in your **NetMind** project. So from Week 1: **keep your captures**, label them (`scan_YYYYMMDD.pcap`, `benign_YYYYMMDD.pcap`), and organise them — they become your training dataset. A scan is one of the easiest anomalies to detect, which makes it the perfect first label.
