# Week 10 · Attacker methodology & recon — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Every week so far has been the **defender's** side. This week you turn around and look through the **attacker's** eyes — not to attack, but because *you can't defend what you don't understand*. You'll learn the **Cyber Kill Chain** and **MITRE ATT&CK**, the difference between **passive and active reconnaissance**, what an attacker learns about an organization before touching it, and — the payoff — how recon shows up in **your logs** so you can detect it and shrink your footprint.

> **Ethics first.** Recon techniques are taught here for **defence**. In the lab you scan only your **own container** and parse **sample data**. Scanning, enumerating, or profiling a host, network, or person you don't own — or don't have **written permission** to test — is unauthorized access, and this course never does it.

---

## Contents

- [Abbreviations (quick reference)](#abbreviations-quick-reference)
- [Why study the attacker](#why-study-the-attacker)
- [The Cyber Kill Chain](#the-cyber-kill-chain)
- [MITRE ATT&CK](#mitre-attck)
- [Passive vs active recon](#passive-vs-active-recon)
- [Your attack surface — what recon reveals](#your-attack-surface--what-recon-reveals)
- [OSINT — defensively](#osint--defensively)
- [Active recon — scanning and enumeration](#active-recon--scanning-and-enumeration)
- [Recon in your logs](#recon-in-your-logs)
- [Reducing your attack surface](#reducing-your-attack-surface)
- [Your NETCONF / NMS tie-in](#your-netconf--nms-tie-in)
- [Rules of engagement](#rules-of-engagement)
- [The through-line](#the-through-line)

---

## Abbreviations (quick reference)

Skim once, then refer back as the terms appear below.

| Term | Expands to | In one line |
|---|---|---|
| **Recon** | Reconnaissance | gathering information about a target before attacking |
| **OSINT** | Open-Source Intelligence | intel from public sources (no touching the target) |
| **Footprinting** | — | building the full profile of a target's internet presence |
| **Attack surface** | — | every point where a target can be reached or attacked |
| **Enumeration** | — | actively listing a target's services, users, shares, paths |
| **Fingerprinting** | — | identifying exact software/OS and **version** of a service |
| **Banner grabbing** | — | reading a service's identifying text (name + version) |
| **Kill chain** | Cyber Kill Chain | Lockheed Martin's 7-stage model of an intrusion |
| **MITRE ATT&CK** | Adversarial Tactics, Techniques & Common Knowledge | a catalogue of real attacker behaviours |
| **TTP** | Tactics, Techniques & Procedures | *what* an attacker wants / *how* / the exact steps |
| **TA0043** | — | ATT&CK's **Reconnaissance** tactic (this week's focus) |
| **C2** | Command and Control | the channel an attacker uses to control a compromised host |
| **CVE** | Common Vulnerabilities and Exposures | a catalogued, ID'd vulnerability (versions → CVEs) |
| **CT** | Certificate Transparency | public logs of every issued cert → leaks subdomains (Wk5) |
| **DNS / WHOIS** | — | name records / domain registration data (public) |
| **SPF / DKIM / DMARC** | — | email-auth records; `DMARC p=none` means spoofable |
| **RoE** | Rules of Engagement | the written scope/permission for any authorized test |
| **NMS** | Network Management System | your domain — the platform that manages network devices |

---

## Why study the attacker

Defence without an attacker's model is guesswork — you harden at random and hope. Studying methodology turns that around:

- You learn **where to look**: attackers follow a predictable sequence, so you know what comes next and where to place controls.
- You learn **what you're exposing**: seeing your own organization through recon tools shows the footprint you're actually presenting.
- You learn **what to detect**: every active technique leaves a trace; knowing the technique tells you exactly what to alert on (the bridge to Week 9).

This is the hinge between Level 1 (foundations/defence) and Level 2 (where you'll *use* these techniques hands-on, against lab targets you own). The goal is a defender who thinks like an attacker — not an attacker.

## The Cyber Kill Chain

The **Cyber Kill Chain** (Lockheed Martin) models an intrusion as **seven sequential links** — the attacker must complete *all* of them; the defender only has to break *one*:

![The seven stages of the Cyber Kill Chain, with Recon highlighted](img/cyber-kill-chain.svg)

**Reconnaissance** (map the target) → **Weaponization** (build the payload) → **Delivery** (get it to the target) → **Exploitation** (run code) → **Installation** (persistence) → **Command & Control** (remote control) → **Actions on Objectives** (steal/encrypt/disrupt). The defender's leverage is that breaking any single link stops the whole chain — and **Recon is the first and cheapest link to disrupt**, before any exploit even exists. You disrupt it two ways: shrink what recon can find (defeat passive) and detect active probing (Week 9).

## MITRE ATT&CK

The Kill Chain is the big picture; **MITRE ATT&CK** is the fine-grained map. It's a continuously-updated **catalogue of real-world attacker behaviours**, organized as **tactics** (the *why* — the goal of a step) containing **techniques** (the *how*). The pre-attack tactics are **Reconnaissance (TA0043)** — e.g. *Active Scanning* (T1595), *Gather Victim Host Information* (T1592), *Search Open Technical Databases* (T1596) — and **Resource Development**. ATT&CK is the shared language of defence: detections, threat reports, and red-team plans all reference technique IDs, so "we're covered for T1595" means something precise. You'll map this week's recon activities to their ATT&CK IDs.

## Passive vs active recon

The single most important distinction in recon is whether a **packet ever touches the target**:

![Passive vs active recon — public sources vs sending packets at the target](img/recon-passive-vs-active.svg)

- **Passive recon** learns from **public / third-party sources** — search engines, the target's own website, **certificate-transparency logs** (subdomains, Week 5), public **DNS/WHOIS**, **job postings** (the tech stack), **document metadata** (usernames), code repos and breach dumps. The target sees **nothing** — no packet reaches it — so it's stealthy and, against public data, generally legal.
- **Active recon** sends **packets at the target** — port scanning, banner/version grabbing, service and OS fingerprinting, web/directory enumeration, live subdomain brute-forcing. It's far richer, but **noisy** (every probe lands in the target's logs) and it **requires authorization** — scan only what you own or are permitted to test.

Attackers start passive (invisible), then go active only where it pays off. Defenders flip it: shrink the passive footprint, and **detect** the active probes.

## Your attack surface — what recon reveals

"Attack surface" is every point where you can be reached or attacked. Recon assembles it from scattered public threads:

![The facets of an org's attack surface and where recon reveals each](img/attack-surface.svg)

**Network services** (open ports + software versions, via scanning), **hosts & subdomains** (dev/staging/jenkins/vpn, via CT logs and DNS), **technology stack** (exact products and versions → known CVEs, via job ads and HTTP headers), **identities** (email/username format, via the site and document metadata), **email spoofability** (via DNS — a `DMARC p=none` means your domain can be forged), and **leaked documents** (authors, software versions, internal paths, via file metadata). Each is a thread an attacker pulls — and each is something you can **cut** if it doesn't need to exist.

## OSINT — defensively

**OSINT (Open-Source Intelligence)** is passive recon from public sources — and the most useful way to practice it is on **yourself**. Run the same searches an attacker would against your *own* organization and you discover the footprint you're actually exposing: a job ad naming your exact OS and database versions, a `dev.` subdomain in the CT logs that was never meant to be public, a PDF whose metadata leaks an internal username and software version. That's exactly the lab exercise — parse sample public artifacts for a fictional company and build the recon profile, then write the recommendations to shrink it. (This course keeps OSINT **defensive**: understanding and reducing exposure, never profiling real people.)

## Active recon — scanning and enumeration

Active recon's workhorse is the **port scan**. `nmap` connects to a range of ports and reports which are **open**, then — with `-sV` — grabs each service's **banner** to identify the exact software and **version**. That version is the prize: it maps directly to known **CVEs**. **Enumeration** goes deeper per service: listing web directories, SMB shares, SNMP values, user accounts. In the lab you run `nmap` against services you start on **`127.0.0.1`** — your own container — which is completely legal and shows you precisely what a scan reveals (including how a default service happily announces its version).

## Recon in your logs

Here's the defender's payoff, straight back to Week 9: **passive recon is invisible, but every active probe is an event you can detect.**

![Mapping active recon techniques to log signatures and detections](img/recon-to-detection.svg)

A **port scan** is one source IP hitting dozens of ports in seconds (firewall/connection logs → a "port scan" alert). **Web enumeration** is a burst of 404/401/403 from one IP with a scanner's User-Agent (web logs → an "enumeration" alert). **Login probing** is repeated `Failed password`/invalid-user lines from one IP — exactly the brute-force signature your Week-9 `log_analyze.py` already catches. Knowing precisely how each technique *behaves* is what lets you write the detection for it — and recon alerts are the **earliest** warning in the whole kill chain.

## Reducing your attack surface

Everything above points at a to-do list — shrink what recon can find:

- **Close ports** you don't need; bind services to localhost/private networks; put admin and infra (Jenkins, Grafana, etcd, databases) **behind the VPN**, never internet-facing.
- **Hide nothing in hostnames** — CT logs are public, so a "secret" subdomain isn't secret; protect it with auth and network controls, not obscurity.
- **Generic job ads** — describe skills, not exact products and versions.
- **DMARC `p=reject`** (with SPF + DKIM) so your domain can't be spoofed.
- **Strip document metadata** before publishing.
- **Patch** so that even a known version has no open CVE.

## Your NETCONF / NMS tie-in

Your management plane is a high-value recon target. An attacker fingerprinting it wants exactly what you've spent this course securing: which **NETCONF/RESTCONF** ports are reachable, what versions they run, whether **Elasticsearch** or **Jenkins** is exposed, and which operators exist (from metadata and job ads). The defence is the mirror of the recon: **minimize the exposed surface** (management ports on a restricted network, non-prod behind the VPN), **avoid version leakage**, and **detect active scanning** against the NMS on the Week-9 log stream. Recon is how an attack on your NMS *begins*; controlling your footprint and watching for probes is how you get the first warning.

## Rules of engagement

Because this is the first offensive-flavoured week, the boundary is explicit and absolute:

- **Only touch what you own or are permitted to test**, in writing. In this lab that means `127.0.0.1` (your container) and the provided sample files — nothing else.
- **Passive recon on public data about your own org is fine**; running active scans/enumeration against third parties is not, regardless of intent.
- A real authorized engagement has a **scope and Rules of Engagement (RoE)** document defining exactly what's in-bounds. No scope, no scan.

## The through-line

Know your enemy to defend yourself. Attackers follow a chain — Recon first — and the earliest, cheapest place to break it is to control what recon can learn and to detect the probes that do reach you. The craft is: see your **attack surface** as the attacker does (passive OSINT on yourself), understand **active** techniques well enough to **detect** them (Week 9), and then **shrink** the surface. In Level 2 you'll run these techniques hands-on against lab targets you own — scanning, enumeration, then the vulnerabilities they uncover. Learn the attacker's map here, ethically and defensively, and every control you've built gains an early-warning system.
