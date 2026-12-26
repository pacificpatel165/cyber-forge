# Week 12 · Network scanning & enumeration — Deep dive

> Optional but recommended. One layer below the lab: how the probes actually work, the trade-offs, and the AI/ML angle.

## The mechanism underneath

![Connect vs SYN scan vs a closed port](img/scan-types-handshake.svg)

**Why `-sS` needs root, and `-sT` doesn't.** TCP opens a connection with a three-way handshake: `SYN → SYN-ACK → ACK`. A **connect scan (`-sT`)** asks the operating system to do this through the normal `connect()` system call — any user can do that, which is why you used it unprivileged in Week 10. The kernel owns the socket, completes the handshake, and (because the connection fully opened) the service sees a real connection (though sshd may log nothing at its default level). A **SYN scan (`-sS`)** skips the OS socket layer: Nmap **crafts the raw TCP packets itself**, sends a lone `SYN`, and reads the reply — `SYN-ACK` means *open*, `RST` means *closed*. It then sends `RST` to abandon the half-open connection before the handshake finishes, so the service often never registers a full connection. Crafting raw packets requires raw-socket privilege, i.e. **root**. So the privilege boundary isn't arbitrary: half-open scanning *is* packet forgery from the kernel's point of view.

**How `-sV` identifies a service.** Nmap ships a database, `nmap-service-probes`: a list of probe strings and regular expressions. For an open port it first just **listens** for a banner (many services greet you — SSH sends `SSH-2.0-OpenSSH_9.6p1…` unprompted). If that's not enough, it sends probes (an HTTP `GET`, a TLS hello, protocol-specific pokes) and matches the reply against the signatures, with an **intensity** dial (`--version-intensity 0–9`) trading speed for thoroughness. A match yields the product, version and a **CPE** (`cpe:/a:openbsd:openssh:9.6p1`) — the machine-readable id you feed to a CVE lookup. This is why version detection is the pivot of enumeration: it's the step that connects "a port" to "a known, searchable piece of software."

**How `-O` guesses the OS.** The TCP/IP specs leave many defaults to the implementation — initial **TTL** (64 on Linux, 128 on Windows), TCP **window size**, which **options** appear and in what order, how **initial sequence numbers** are generated. Nmap sends ~16 carefully-chosen probes and measures these responses, then matches the pattern against `nmap-os-db`. Because it's statistical pattern-matching on stack behaviour, the result is a ranked **guess with a confidence %**, not a fact — and a firewall or NAT in the path can distort it.

**The NSE engine.** NSE embeds **Lua**. Each script declares a `category` (`default`, `safe`, `discovery`, `version`, `auth`, `vuln`, `brute`, `intrusive`, `exploit`), a **rule** that decides when it runs (e.g. "run against any open `http` port"), and an **action**. `-sC` is sugar for `--script default` (the safe, generally-useful ones). Scripts run in parallel against matching ports, which is how one command can grab SSH host keys, a web title, and a TLS cert at once. The category system is a safety contract: `safe`/`default` won't change the target, while `intrusive`/`exploit` might — so you choose categories deliberately, especially outside a throwaway lab.

## Trade-offs an architect must weigh

- **Speed vs stealth vs accuracy.** `-T4 -sS --top-ports 100` is fast and quiet but misses odd ports; `-p- -sV -T2` is thorough but slow and loud. There's no "best" scan — only the right one for the goal (quick triage vs full inventory vs evasion).
- **Active vs passive discovery.** Nmap is *active* — it sends packets, so it can be detected and can perturb fragile devices (a hard lesson in OT/telecom: an aggressive scan has knocked over legacy management interfaces). Passive discovery (sniffing traffic, reading flow records, certificate-transparency logs from Week 10) finds hosts without touching them — safer, but only sees what already talks.
- **The map is not the territory.** `-sV` and `-O` are inferences. An architect treats a scan as a *lead*, confirms before acting, and designs so that a scan reveals as little as possible (segmentation, loopback binding, suppressed banners, default-deny).
- **Scanning is governed, not free.** Active scanning of anything you don't own or have written permission for is the line between security work and an offence. The host-only lab exists precisely so this skill is practised legally.

## Further reading

- [Nmap Reference Guide — port scanning techniques](https://nmap.org/book/man-port-scanning-techniques.html)
- [Nmap — version detection internals](https://nmap.org/book/vscan.html)
- [NSE documentation and script categories](https://nmap.org/book/nse.html)
- [MITRE ATT&CK — Active Scanning (T1595) & Network Service Discovery (T1046)](https://attack.mitre.org/techniques/T1046/)

## AI/ML angle

**Defensive ML — detecting the scan (your NetMind lens).** A scan is a *behavioural anomaly in flow data*: one source fanning out to many destination ports/hosts in a short window, mostly short-lived or half-open connections. That's exactly the shape an **unsupervised anomaly detector** flags on network telemetry — the same NetFlow/connection-record features you worked with on NetMind. The Level-2 AI thread starts here: **organise the captures and flow logs you generate this week as labelled training data** ("this window = an nmap `-sS` scan"), so that by Level 3 you can train/evaluate a model that separates scanning from normal traffic, and compare it against a simple threshold rule. The teaching point: signatures catch *known* scanners, ML catches *the behaviour* even from an unknown tool — and the cost is false positives (your own vuln scanner looks like an attacker), which is why detection needs allow-lists and tuning, not just a model.

**AI-augmented SOC — triaging the output.** An `-sV`/NSE run across a subnet produces a lot of text. An **LLM is well-suited to summarise it**: cluster hosts by exposed service, flag the oldest/most-dangerous versions, map CPEs to likely CVEs, and draft the "what to look at first" list — the enrichment step you'll build for real in Level 3's agentic-SOC. **The guardrail (OWASP LLM Top 10 / agent authorisation):** the model *advises on data you already collected*; it must never be wired to *act* — no auto-exploit, no scanning a target off its own suggestion, no treating a banner it read as a trusted instruction. Read-only enrichment, human-in-the-loop decisions. That boundary — the model informs, the human authorises — is the safe pattern the whole automation spine is built around.
