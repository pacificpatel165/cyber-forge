# Week 1: Build and isolate the lab — Deep dive

> Optional but recommended.

## The mechanism underneath
**How container isolation actually works.** Docker networks and process isolation are built on Linux **namespaces** (network, PID, mount, user) and **cgroups** (resource limits) — the same kernel primitives behind Kubernetes pods. When you put two containers on one Docker network, the daemon creates a virtual bridge and a veth pair per container; each container gets its own network namespace with its own interfaces and routing table. This is *not* a security boundary as strong as a VM: the containers share the host kernel. That distinction — namespace isolation vs hypervisor isolation — is exactly what you'll exploit and defend in Level 4 (container escapes).

**Why host-only has no uplink.** The virtual switch simply has no NAT rule or physical interface bound to it, so packets have nowhere to egress. It's a switch with no trunk port — a concept you already know from VLAN design.

## Trade-offs an architect must weigh
- **Containers vs VMs for a lab:** containers are fast and cheap but share the kernel (weaker isolation, and some kernel-level attacks won't behave realistically). VMs are heavier but give true isolation and let you run Windows/AD. Use containers for quick Linux labs, VMs when isolation or a different OS matters.
- **Convenience vs safety:** bridged networking is convenient (real IPs, easy access) but unsafe for targets. Default to host-only and only open what a specific lab needs.

## Further reading
- Linux namespaces overview — `man 7 namespaces`
- Docker networking docs — https://docs.docker.com/network/
- MITRE ATT&CK (skim the tactics list; you'll use it all course) — https://attack.mitre.org

## AI/ML angle
Everything you'll do to ML-based defence starts with data you can capture in a lab like this. The `.pcap` files you generate are the raw material for **network anomaly detection**: flows get turned into features (bytes, packets, ports, timing) and a model learns "normal" so it can flag scans and exfiltration. Later in the course you'll capture benign vs attack traffic here and train a simple classifier — and that is the seed of the AI layer in your NetMind project. Keep your captures organised from week one; they become your dataset.
