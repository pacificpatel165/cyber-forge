# Week 10 · Attacker methodology & recon — Questions

> Answer without looking first, then expand **Show … answers** under each level to check.

## 🟩 Basic (recall + understanding)

1. What's the defining difference between **passive** and **active** recon, and which one does the target detect?
2. Name the first four stages of the **Cyber Kill Chain**, and which stage this week is about.
3. What is **MITRE ATT&CK**, and what's the difference between a **tactic** and a **technique**?
4. Name three public **OSINT** sources and what each leaks.
5. In `nmap -sV`, what does `-sV` add over a plain port scan, and why does the attacker care?

<details><summary>🟩 Show Basic answers</summary>

1. **Passive** learns from public/third-party sources and sends **no packet to the target** (invisible); **active** sends packets **at the target** (port scans, enumeration) and is therefore **logged and detectable**. The target detects active recon, not passive.
2. **Reconnaissance → Weaponization → Delivery → Exploitation** (then Installation, C2, Actions on Objectives). This week is **Reconnaissance** — the first link.
3. **MITRE ATT&CK** is a catalogue of real-world attacker behaviours. A **tactic** is the attacker's *goal* for a step (e.g. Reconnaissance, TA0043); a **technique** is a *specific way* to achieve it (e.g. Active Scanning, T1595). Detections and reports reference technique IDs as a shared language.
4. Any three: **certificate-transparency logs** (subdomains), **DNS/WHOIS** (hosts, mail provider, spoofability), **job postings** (tech stack + versions), **document metadata** (usernames, software, internal paths), **search engines / the target's site** (general footprint), **breach dumps / code repos** (credentials, secrets).
5. `-sV` grabs each service's **banner** and identifies the exact **software and version**. The attacker cares because a precise version maps directly to known **CVEs** — fingerprint → vulnerability → exploit.

</details>

## 🟦 Mid (apply + analyse)

1. Why are **certificate-transparency logs** a recon goldmine, and why can't you hide a subdomain just by keeping its name secret?
2. A job posting lists "Ubuntu 22.04, PostgreSQL 14, Jenkins." Why is that dangerous?
3. How does an active **port scan** appear in logs, and how would you detect it?
4. What does **`DMARC p=none`** let an attacker do, and what's the fix?

<details><summary>🟦 Show Mid answers</summary>

1. Every publicly-trusted certificate is logged to public, append-only **CT logs** (Week 5) — so *every* hostname anyone ever got a cert for is searchable (e.g. via crt.sh), including `dev.`, `staging.`, `jenkins.`. You can't hide a subdomain by obscurity because issuing it a cert **publishes its name** to the whole world. Protect such hosts with authentication and network controls (VPN), never with a "secret" name.
2. It pins the **exact versions** of your stack, which an attacker maps directly to **known CVEs** for those versions — turning "what might be vulnerable?" into "here is the published exploit for *this* version." It also tells them which services (Jenkins, databases) are worth hunting for. Describe **skills**, not products and versions.
3. A port scan is **one source IP connecting to many ports in a very short time**, producing a burst of connection attempts / refused-connection or SYN log lines across ports. Detect it with a **threshold rule**: *N distinct ports from one source IP within a minute → alert* (firewall/connection logs). It's the same shape of detection as Week 9's brute-force rule, over different logs.
4. `DMARC p=none` means the domain has **no enforcement** — receivers are told to monitor but **not reject** spoofed mail — so an attacker can **send email that appears to come from your domain** (phishing your staff/customers). Fix: move to **`p=reject`** (after SPF + DKIM are correctly set and you've checked legitimate senders), so forged mail is dropped.

</details>

## 🟪 Advanced (design + evaluate — architect level)

1. An attacker is reconning your NMS. Walk their likely **passive → active** sequence, and name the **control + detection** you'd place at each step.
2. You're **authorized** to recon a client. What must be in place before you send a single packet, and how do you operate legally and appropriately?
3. Dev and staging environments **must** exist. How do you keep them from becoming a recon/attack avenue?
4. Argue **why recon is the best kill-chain link to invest defensive effort in** — then give the strongest counterargument.

<details><summary>🟪 Show Advanced answers</summary>

1. **Passive first:** CT logs + DNS → your subdomains and mail setup (*control:* non-prod behind VPN, DMARC reject; *detection:* none — it's invisible, so rely on prevention). Job ads + site + doc metadata → tech stack, usernames (*control:* generic ads, metadata stripping). **Then active:** port scan of exposed hosts → open NETCONF/RESTCONF/Elastic ports (*control:* management ports on a restricted network; *detection:* port-scan threshold rule). Version/banner grab → software versions (*control:* suppress banners, patch; *detection:* the same scan alert). Login probing → valid accounts (*control:* MFA, lockout; *detection:* Week-9 brute-force rule). The theme: **prevent** what you can't see, **detect** what you can.
2. A signed **scope and Rules of Engagement (RoE)** document: exactly which IPs/domains/hosts are in-bounds, which techniques are allowed, the time window, points of contact, and handling of any sensitive data found. Plus authorization from someone empowered to give it (not just "a guy said ok"). You stay in-scope at all times, avoid denial-of-service unless explicitly permitted, log your own activity, and stop/report if you find something critical or stray out of scope. **No scope, no scan** — intent doesn't make an unauthorized scan legal.
3. Treat non-prod as **first-class attack surface, not an afterthought**: put it **behind the VPN / zero-trust access** so it isn't internet-reachable; give it **its own credentials** (never share prod secrets or real customer data into staging); **patch and monitor it like prod**; and don't rely on its hostname being obscure (CT logs expose it). The goal is that discovering `staging.` yields *nothing reachable* without authenticating.
4. **For:** the attacker must complete every link but you only need to break one, and recon is the **earliest and cheapest** — it happens before any exploit exists, costs the attacker little to attempt (so disrupting it is high-leverage), and controlling your footprint also shrinks the surface for *every* later stage. Recon detections are your earliest warning. **Counter:** passive recon is **undetectable and unpreventable at the source** (you can't stop someone reading public data), so defence there is limited to reducing exposure, not stopping the activity; and a determined attacker will get *some* recon regardless. So recon-stage effort must be **paired** with defence-in-depth at the later, more controllable links (exploitation, installation, C2) — it's the best *first* investment, not the only one.

</details>
