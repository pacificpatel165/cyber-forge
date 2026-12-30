# Week 1: Build and isolate the lab — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> Time: ~45 min. Read once, then skim the summary before the lab. A rendered picture of the three network modes is in `./img/network-modes.svg`; the same diagrams are drawn in ASCII below so they read anywhere (GitHub, Confluence, a terminal).

---

## Contents

- [Why this matters](#why-this-matters)
- [The three network modes (the core idea)](#the-three-network-modes-the-core-idea)
  - [1. NAT — "reach out, nothing reaches in"](#1-nat--reach-out-nothing-reaches-in)
  - [2. Host-only — "VMs and host talk; no internet"](#2-host-only--vms-and-host-talk-no-internet)
  - [3. Bridged — "a full member of your real LAN" (avoid for targets)](#3-bridged--a-full-member-of-your-real-lan-avoid-for-targets)
- [Containers vs VMs (what you'll actually use this week)](#containers-vs-vms-what-youll-actually-use-this-week)
- [Snapshots (and the container equivalent)](#snapshots-and-the-container-equivalent)
- [Packet capture — build this habit now](#packet-capture--build-this-habit-now)
- [Networking / telecom analogy (one line each)](#networking--telecom-analogy-one-line-each)
- [Key terms](#key-terms)
- [Summary](#summary)

---

## Why this matters
Before you attack or defend anything, you need a place where mistakes are free. A **security lab** is a set of machines you fully control, cut off from any network you care about, so that malware, scans, and exploits can't escape — and so that nothing you do is illegal.

Getting isolation right on day one *is* the first security lesson. It is the same reasoning you already apply at the device level: you put a management interface on an out-of-band network, you keep the control plane away from the data plane, you never expose a router's NETCONF/SSH port to the public internet. A deliberately vulnerable machine is far more dangerous than a router's mgmt port — it is *built* to be broken into — so it gets the strictest isolation of all.

Everything else in this course runs inside the lab you build this week. If the isolation is wrong, a scan or an exploit can leak onto your home LAN, hit a device you didn't mean to touch, or violate your ISP's terms. So we build it carefully, and we prove it is isolated before we trust it.

## The three network modes (the core idea)
A virtual machine or a container has to be *attached* to some network. There are three standard ways to attach it, and each one decides two things: **can it reach out to the internet/LAN?** and **can the internet/LAN reach in?** Learn these three and you understand 90% of lab networking.

```
                 Can it reach OUT?      Can things reach IN?
  NAT                 YES                     NO
  Host-only           NO (no internet)        NO (from the LAN)   — VMs+host only
  Bridged             YES                     YES  (fully exposed on your LAN)
```

### 1. NAT — "reach out, nothing reaches in"
The VM shares the host's IP to get to the internet (for updates, package installs), but it sits behind a private address that the outside world cannot dial into. This is exactly a device behind CGNAT with no port-forward, or a host allowed **egress** through a firewall that **denies ingress**.

```
   NAT
   ┌───────────────────────── your host (Windows/WSL2) ─────────────────────────┐
   │                                                                            │
   │   ┌──────────┐    private IP     ┌─────────────┐                           │
   │   │   VM     │ ───────────────►  │  NAT engine │ ──────►  Internet  ✔ out  │
   │   │ 10.0.2.x │ ◄───replies only  │ (host addr) │ ◄──────  (replies)        │
   │   └──────────┘                   └─────────────┘                           │
   │        ▲                                                                   │
   │        └──  unsolicited inbound from LAN/Internet  ->  BLOCKED             │
   └────────────────────────────────────────────────────────────────────────────┘
```

### 2. Host-only — "VMs and host talk; no internet"
The VMs and the host share a private virtual switch with **no uplink** to the outside. Nothing egresses, nothing ingresses. This is your **attack network**: the attacker box and the target talk to each other and to nothing else. It is a lab VLAN with no trunk port.

```
   HOST-ONLY  (the attack network)
   ┌───────────────────────── your host ─────────────────────────┐
   │                                                              │
   │   ┌──────────┐          ┌──────────┐                         │
   │   │  Kali    │◄────────►│  Target  │      (they see each      │
   │   │ attacker │  virtual │  victim  │       other + the host)  │
   │   └──────────┘  switch  └──────────┘                         │
   │        ▲   no uplink to the outside world                    │
   └────────┼─────────────────────────────────────────────────────┘
            ✗  Internet / home LAN  — UNREACHABLE
```

### 3. Bridged — "a full member of your real LAN" (avoid for targets)
The VM gets its own IP on your physical LAN, as if it were another laptop plugged into your switch. Everything on the LAN can reach it, and it can reach everything. Convenient, and **dangerous for a target**: a vulnerable box on bridged networking is exposed to every device in your home (and anything that has already compromised one of them).

```
   BRIDGED  (do NOT use for vulnerable targets)
        home LAN  192.168.1.0/24
   ┌──────┬──────────┬───────────────┬─────────────┐
   │      │          │               │             │
 router  laptop   phone         ┌──────────┐   printer
                                │   VM     │  ◄─ its own LAN IP,
                                │192.168.1.x│     fully exposed
                                └──────────┘
```

**Rule of thumb:** target boxes get **host-only** (or an isolated container network). Give a machine **NAT** *only* while it genuinely needs the internet — e.g. to install tools — and prefer to isolate it again afterwards.

## Containers vs VMs (what you'll actually use this week)
You already run **WSL2 + Ubuntu + Docker**, so Week 1 uses **Docker containers** instead of heavy VirtualBox VMs. The three modes above map onto Docker like this:

| VM concept | Docker equivalent | Note |
| --- | --- | --- |
| Host-only network | a **user-defined bridge network** you create (`docker network create …`) | containers on it reach each other by name; not published to your LAN |
| NAT (egress only) | the default outbound path every bridge network gets | this is how `apt install` works inside a container |
| Bridged (LAN IP) | `--network host` or a macvlan | avoid for targets |
| Fully offline | add `--internal` to the network | blocks the container's outbound internet too |

One honesty note you'll prove in the lab: a normal Docker bridge network still lets containers reach **out** to the internet (that's how they install packages). It only stops the **LAN from reaching in**. True "no internet at all" needs the `--internal` flag — which you can't use while you're still installing tools. We'll cover both.

VirtualBox VMs (with real host-only networking and true OS isolation) arrive in **Level 3**, when we need Windows/Active Directory.

## Snapshots (and the container equivalent)
A **snapshot** is a saved point-in-time state of a machine. You take one before a risky step, break the box, and revert in seconds. It is the lab version of a config rollback you already know — NETCONF `confirmed-commit`, where a risky change auto-reverts unless you confirm it.

- **VirtualBox VMs (Level 3+):** right-click → *Take Snapshot* before each lab; *Restore* to undo.
- **Containers (this week):** containers are cheap and disposable, so the usual move is **rebuild** — delete and recreate in seconds. When you *do* want to freeze a configured state, `docker commit <container> <image:tag>` saves it as an image you can re-run later. You'll do this once in the lab so the concept isn't just words.

## Packet capture — build this habit now
`tcpdump` and Wireshark let you see the **actual bytes on the wire**. You already read protocols for a living, so this is where your telecom background pays off immediately: a port scan, a handshake, an exploit — they are all just packets, and you can watch them. From Week 1, every time something happens on the network, your instinct should be "capture it and look."

## Networking / telecom analogy (one line each)
- **Host-only** = a lab VLAN with no trunk to the outside.
- **NAT** = a device reaching a management server through a firewall that permits egress, denies ingress.
- **Bridged** = putting the box straight onto the access VLAN with a real IP.
- **Snapshot** = `confirmed-commit` rollback — make a risky change knowing you can revert.
- **Packet capture** = a SPAN/mirror port you can attach at will.

## Key terms
| Term | Meaning |
| --- | --- |
| Hypervisor | Software that runs VMs (VirtualBox; WSL2 uses a lightweight VM too) |
| Container | An isolated process tree sharing the host kernel (Docker) — lighter than a VM |
| Host-only network | Isolated virtual network: VMs/containers + host only, no internet path in from the LAN |
| User-defined bridge | The Docker network you create for the lab; gives name-based DNS between containers |
| `--internal` network | A Docker network with outbound internet also blocked |
| Snapshot | Saved machine state you can revert to (`docker commit` is the container analogue) |
| Guest / host | Guest = the VM/container; host = your physical machine (Windows + WSL2) |
| Attack box / target | The machine you attack *from* / the machine you attack |

## Summary
- A lab is machines you control, isolated so mistakes are free and legal.
- Three network modes: **NAT** (out only), **host-only** (VMs+host only), **bridged** (full LAN member — avoid for targets).
- This week uses Docker: a **user-defined bridge** is your host-only-style attack network; add **`--internal`** for full isolation.
- **Snapshot** before risky steps; for containers, rebuild or `docker commit`.
- Learn to **read packets** from day one — it's your fastest win and plays straight to your strengths.
