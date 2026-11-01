# Week 10 · Attacker methodology & recon — Deep dive

> One sitting, ~40 min. The mechanism under the lab — how `nmap` actually probes, where recon data really comes from, and the modern defensive discipline (attack-surface management) — then the AI/ML and detection angles. Links are **optional**.

## How nmap actually scans — and how detectable each way is

A port scan is just "try to start a TCP connection and see what happens," but *how* you try changes everything:

- **`-sT` (TCP connect)** — completes the full three-way handshake (`SYN → SYN-ACK → ACK`). It needs **no special privileges** (it uses the OS's normal `connect()`), which is why it works unprivileged in the lab — but it's the **noisiest**: every connection fully opens, so it lands in application and connection logs.
- **`-sS` (SYN / "half-open")** — sends `SYN`, reads the `SYN-ACK` to learn the port is open, then sends `RST` instead of completing. It needs **root** (raw sockets) but is faster and historically stealthier (no full connection to log at the app layer). Modern firewalls log it anyway.
- **`-sV` (version detection)** — after finding a port open, it sends service-specific **probes** and matches the responses against a database of thousands of signatures to name the software and version. This is the step that turns "port 8000 is open" into "SimpleHTTPServer 0.6, Python 3.x" — the CVE-mappable prize.
- **Timing (`-T0`…`-T5`)** — scan speed is a knob. A **low-and-slow** scan (`-T0/-T1`, spread over hours) stays under threshold-based detections; a `-T4` scan is fast but obvious. This is the core tension for the defender's detection: a simple "N ports in a minute" rule is evaded by patience.

The takeaway for detection: you can't rely on one threshold. Combine rate-based rules with **deception** (below) and behavioural baselining.

## Where recon data really comes from

Passive recon is a surprisingly deep well, and most of it is *someone else's* data about you:

- **Certificate Transparency (crt.sh)** — every publicly-trusted cert is logged (Week 5), so CT is a free, authoritative **subdomain** list you can't opt out of.
- **Shodan / Censys** — these services **continuously scan the entire internet** and let anyone query the results. So an attacker can learn your open ports and service versions **without scanning you** — someone already did, and it's passive *for them*. (Defensively: query Shodan for *your own* IP ranges to see what the world sees.)
- **DNS / WHOIS / RDAP** — hosts, mail provider, and (historically) registrant details.
- **Google dorking** — targeted search operators (`site:`, `filetype:`, `intitle:`) that surface exposed files, login pages, and indexed secrets.
- **Breach corpora** — credential dumps (e.g. checked via Have I Been Pwned's k-anonymity API, Week 6) reveal which of your users' passwords are already public.
- **Code repos** — public GitHub often leaks internal hostnames, API keys, and architecture in commits.

The defensive lesson: **assume all of this is known.** Security that depends on any of it being secret is already broken.

## Attack Surface Management — recon, turned defensive

The modern discipline that formalizes "recon yourself" is **Attack Surface Management (ASM)**, and its external variant **EASM**. The idea: **continuously** run the attacker's passive+active discovery against your *own* perimeter — enumerate your domains, subdomains (via CT), IPs, open ports, exposed services and their versions — and track the result over time, alerting when something new and unexpected appears (a forgotten `staging.` box, a database suddenly internet-facing, an expired-but-still-serving cert). It's this week's lab as a standing control. For you, ASM is a natural fit: it's recon tooling pointed inward, feeding the same Elastic stack your detections already use.

## Detecting recon — beyond thresholds

Threshold rules ("N ports / minute") catch the loud scans but miss the patient ones, so mature detection adds:

- **Deception / honeytokens** — a service or credential that has **no legitimate use**, so *any* interaction with it is malicious by definition. A honeypot port that no real client ever connects to turns a low-and-slow scanner's single probe into a high-confidence alert — no threshold needed. Honeytoken files, fake DNS records, and canary accounts work the same way.
- **Behavioural baselining (UEBA, Week 9)** — a source that suddenly touches ports/paths/accounts it never has before is anomalous even at low volume.
- **Correlation** — recon rarely stands alone; a scan *followed by* a login attempt *followed by* an exploit attempt from the same source is a far stronger signal than any one event. Stitching them (by source IP, by `corr_id`) is where detection becomes investigation.

## The AI/ML angle — recon at machine speed, both ways

Recon is being automated hard, and it cuts both ways — your differentiator is understanding both:

- **Offensive automation (the threat):** LLMs now **correlate and summarize OSINT** at scale — ingesting a company's job ads, CT logs, GitHub, and breach data and emitting a ranked target profile and even draft phishing lures in seconds. What took an analyst a day is near-instant. This is dual-use: the same summarization that helps you audit *your* footprint helps an attacker map *theirs*. Treat AI-assisted recon as a capability your adversary now has.
- **Defensive automation (your side):** AI-driven **ASM** that continuously discovers and prioritizes your exposure; **anomaly detection** that flags scanning/enumeration without fixed thresholds; and the **LLM-assisted SOC** (your Level-3 build) that triages a recon alert — pulls the related events, checks the source's reputation and history, and proposes whether it's a scan worth escalating. The hard part remains **signal, not verdict**: AI ranks and enriches; a human decides.

The honest framing: automation raises the *volume* and *speed* of recon on both sides. The defender who wins is the one whose footprint is already small (less for any tool to find) and whose detections are already written (so machine-speed probing meets machine-speed alerting).

## Your NETCONF / NMS tie-in

Your management plane is a prime recon target precisely because it's valuable — control of the device fleet. An attacker's profile of your NMS comes straight from this week's sources: **CT logs** for its hostnames, **job ads** for its stack (NETCONF/RESTCONF, Elasticsearch), **scanning** for exposed management ports and versions, **metadata** for operator usernames. The defence is the mirror: run **ASM against your own NMS perimeter**, keep management interfaces on a **restricted network** (never internet-facing), **suppress version banners** and patch, enforce **DMARC reject** against operator-phishing, and feed **port-scan / enumeration detections** into the Week-9 Elastic stream. Recon is where an attack on the NMS begins; a small footprint plus early detection is how you get the first — and cheapest — chance to stop it.

## Optional links (follow on a revisit)
- **MITRE ATT&CK** — Reconnaissance (TA0043) and Resource Development (TA0042) tactics.
- **Lockheed Martin** — the original *Cyber Kill Chain* paper.
- **crt.sh** (CT search), **Shodan** / **Censys** (internet-wide scan data), **Have I Been Pwned** (breach corpora).
- **nmap.org** — the reference book (scan types, NSE scripts, timing).
- **OWASP Amass** / **OWASP ASM** guidance — open-source attack-surface discovery done defensively.
