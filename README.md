# cyber-forge

A hands-on cybersecurity learning path — from foundations to security architect — built for someone with a deep networking, Linux and systems background. Every topic is learned by understanding it, breaking it in a lab, fixing it, and detecting it.

**Owner:** Prashant · **Started:** October 2026 · **Target:** Security architect, ~18 months
**Certifications as checkpoints:** Security+ → CKA → CKS → CISSP

## What's in here
- `docs/how-to-use.md` — the weekly rhythm and the 5-part structure. **Read this first.**
- `templates/` — the file templates every topic uses.
- `level-1-foundations/` … `level-5-architect/` — the weeks, each a folder of 5 parts + your notes.
- `ai-security/` — the AI/ML spine that runs through every level.
- `labs/` — reusable docker-compose files and helper scripts.
- `PROGRESS.md` — where you track what's done.

## The learning loop
Understand it → see it on the wire or in the logs → break it in the lab → fix it → detect it → write it up.

## The five levels
1. **Foundations** (wk 1–10) — lab, Linux security, crypto, identity, attacker methodology
2. **Core practitioner** (wk 11–24) — network & web/API attacks and defences → **Security+**
3. **Offence & defence in depth** (wk 25–40) — privesc, Active Directory, SIEM, incident response
4. **Cloud-native & cloud** (wk 41–62) — containers, Kubernetes, AWS → **CKA → CKS**
5. **Architect** (wk 63–78) — threat modelling, zero trust, AI/LLM security, capstone → **CISSP**

## Environment
Ubuntu (WSL2) + Docker as the base; Kali for tooling; VirtualBox for the Windows/AD lab; a local Kubernetes cluster and an AWS free-tier account later. See `docs/how-to-use.md`.

## Rules of engagement
Attack only systems you own or platforms that grant permission. Never touch your employer's network, your ISP, or any public IP.
