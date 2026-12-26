# Week 12 · Network scanning & enumeration — Theory

> Time: ~45 min. Read once, skim the summary, then open `02-lab.md` and scan your lab.

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview** (scan simulator, defence switches, missions, questions). GitHub and the "HTML Preview" extension show it empty, because they block scripts. Every command with its flags and real output: [`06-commands.md`](06-commands.md).

This is the first week of **Level 2**. In Level 1 you hardened a host you already controlled. Now you learn to **map a target you don't** — which is exactly what both an attacker and a defender do first. You can't exploit, and you can't protect, a service you haven't discovered.

![Nmap's scan pipeline](img/nmap-phases.svg)

---

## Abbreviations (quick reference)

| Short | Full name |
| --- | --- |
| **Nmap** | Network Mapper (the scanner) |
| **NSE** | Nmap Scripting Engine |
| **TCP** | Transmission Control Protocol (connection-oriented) |
| **UDP** | User Datagram Protocol (connectionless) |
| **SYN / ACK / RST / FIN** | TCP flags: Synchronize / Acknowledge / Reset / Finish |
| **ICMP** | Internet Control Message Protocol (ping lives here) |
| **ARP** | Address Resolution Protocol (IP → MAC on a LAN) |
| **OS** | Operating System |
| **CPE** | Common Platform Enumeration (a standard id like `cpe:/a:openbsd:openssh:9.6p1`) |
| **CVE** | Common Vulnerabilities and Exposures (a catalogued flaw) |
| **CIDR** | Classless Inter-Domain Routing (the `/24` in `192.168.56.0/24`) |
| **TTL** | Time To Live (hop counter in an IP packet; hints at OS) |
| **Banner** | the identifying text a service sends when you connect |

---

## Why this matters

Every intrusion framework — the **Cyber Kill Chain** (Week 10) and **MITRE ATT&CK** — puts *reconnaissance* and *discovery* before exploitation. Scanning is how you turn "there's a machine at `192.168.56.20`" into "it runs an FTP server from 2010, an old Apache, and MySQL with no password" — a concrete, attackable (or defendable) picture.

The same tool serves both sides. The red team scans to find the way in; the blue team scans its **own** estate to find what's exposed *before* the attacker does, and watches for scans as an early warning. You're learning the attacker's first move so you can design the defence against it.

---

## Core concepts

**Host discovery — "who's alive?"** Before scanning ports, Nmap finds live hosts on a range (e.g. `192.168.56.0/24`). On a local network it mostly uses **ARP** (ask "who has this IP?" — a reply means the host exists); across routers it falls back to **ICMP** echo and probes to a couple of common ports. `-sn` does discovery *only*, no port scan.

**Ports and their three states.** A port scan asks each port "are you open?" and classifies the answer:

- **open** — a service is listening and accepted the probe (the interesting ones).
- **closed** — nothing is listening, but the host actively said so (a TCP **RST**).
- **filtered** — no clear answer came back; a **firewall** is silently dropping the probe. "Filtered" is itself information: something is guarding that port.

![The three port states](img/port-states.svg)

The same idea as an animation, using real packet timings:

![Three knocks: an open door, a closed door and a firewall wall](img/knock-doors.gif)

**Scan types — how Nmap asks the question.** TCP's normal setup is a **three-way handshake**: `SYN → SYN-ACK → ACK`.

- **`-sT` TCP connect scan** — completes the full handshake using the operating system's normal `connect()` call. Needs no special privilege (you used this in Week 10), but it's the *noisiest*: every connection fully opens, so it's easy to log.
- **`-sS` SYN / "half-open" scan** — sends `SYN`, and if it gets `SYN-ACK` it knows the port is open but replies with `RST` to tear the connection down *before* it completes. Faster and quieter; needs **root** (it crafts raw packets). This is Nmap's default when run as root.
- **`-sU` UDP scan** — UDP has no handshake, so Nmap infers state from silence vs an ICMP "port unreachable". Slow and ambiguous, but DNS, SNMP and DHCP live on UDP, so it matters.

**Service & version detection — `-sV`.** An open port tells you *something* listens; `-sV` tells you *what*. Nmap connects, reads the banner, and sends probes from its `nmap-service-probes` database until the reply matches a signature — turning "80/tcp open http" into "nginx 1.24.0 (Ubuntu)". That exact version is what you map to CVEs.

**OS detection — `-O`.** Different operating systems build TCP/IP packets with subtly different defaults (initial TTL, window size, options ordering). Nmap sends a battery of probes and matches the responses against a fingerprint database to **guess the OS** — a best-effort guess, given as a percentage.

**NSE — the Nmap Scripting Engine.** Nmap embeds a Lua scripting engine with ~600 ready scripts grouped by **category**: `default` (safe, run by `-sC`), `discovery`, `auth`, `vuln`, `brute`, and more. Scripts do the deeper enumeration — grab the SSH host keys, list web directories (`http-enum`), pull a TLS certificate, check a known CVE. NSE is what turns Nmap from a port scanner into an enumeration platform.

**Timing & stealth — `-T0..-T5`, `--top-ports`.** `-T4` is the usual fast-but-sane speed; `-T0/-T1` crawl to evade rate-based detection; `--top-ports 100` scans only the 100 most common ports instead of all 65,535. Stealth matters on a real engagement; in your isolated lab, scan fast.

---

## Networking / telecom analogy

This is your home turf wearing a security hat. **Host discovery is an SNMP/ARP sweep of a management subnet** — "which devices answer on this segment?" A **port scan is enumerating which management interfaces a device exposes** — does it answer on 161 (SNMP), 830 (NETCONF), 443 (RESTCONF)? **`-sV` version detection is the NETCONF `<hello>` capabilities exchange**: you connect and the far end tells you exactly what it is and what it supports — except here the *target volunteers it to anyone who asks*, which is the security problem. And **"filtered" is an access-control list silently dropping your probe** on the management plane — the same signal you'd read as "a firewall sits in front of this device." You already think in planes, segments and capability negotiation; scanning is those ideas pointed at an untrusted host.

---

## Key terms

| Term | Meaning |
| --- | --- |
| **Host discovery** | finding which IPs are live before scanning ports (`-sn`) |
| **Port state** | open / closed / filtered — the scanner's verdict per port |
| **Three-way handshake** | TCP's `SYN → SYN-ACK → ACK` connection setup |
| **SYN / half-open scan** | `-sS`: open without completing the handshake (quieter, needs root) |
| **Connect scan** | `-sT`: full handshake via the OS (no root, noisier) |
| **Service/version detection** | `-sV`: identify the product + version behind an open port |
| **OS fingerprinting** | `-O`: guess the OS from TCP/IP stack behaviour |
| **NSE** | Nmap Scripting Engine — Lua scripts for deep enumeration (`-sC`, `--script`) |
| **Attack surface** | the sum of a host's reachable services — what scanning measures |
| **Enumeration** | going from "a port is open" to "here is exactly what's behind it" |

---

## Summary (5 bullets)

- **Scanning is step one for both sides** — you can't attack or defend a service you haven't discovered.
- **Ports have three states:** open (a service answers), closed (host says no), filtered (a firewall is silently dropping) — and *filtered* is itself a clue.
- **Scan type = how you ask:** `-sT` connect (no root, loud), `-sS` SYN/half-open (root, quiet, the default), `-sU` for UDP services.
- **`-sV` and `-O` add identity:** the exact service version (→ CVEs) and a best-effort OS guess; **NSE** (`-sC`, `--script`) does the deep enumeration.
- **Save and parse the output** (`-oA`) so code, not your eyes, turns a scan into an inventory — the automation habit Level 2 builds.
