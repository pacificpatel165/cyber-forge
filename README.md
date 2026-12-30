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
| Level | Weeks in this repo | Focus | Checkpoint | Content |
|---|---|---|---|---|
| 1 Foundations | 1–11 | lab, Linux security, crypto, identity, attacker methodology | hardening repo | built |
| 2 Core practitioner | 12–25 | network and web/API attacks and defences | Security+ | built |
| 3 Offence and defence in depth | 26–41 | privilege escalation, Active Directory, SIEM, incident response | | not built yet |
| 4 Cloud-native and cloud | 42–63 | containers, Kubernetes, AWS | CKA, CKS | not built yet |
| 5 Architect | 64–79 | threat modelling, zero trust, AI security, capstone | CISSP | not built yet |

Week 6 of the original plan was split in two, so repo week numbers are one higher than the plan's from Week 7 on.

**Start here:** [all lessons](docs/lessons.md) · [progress](PROGRESS.md)

**Check the repo:** `python3 tools/check_repo.py` (also runs on GitHub after each push).

**Portfolio:** [secure-fastapi-lab](https://github.com/pacificpatel165/secure-fastapi-lab) (public) · linux-hardening-lab (in progress)

## Environment
Ubuntu (WSL2) + Docker as the base; Kali for tooling; VirtualBox for the Windows/AD lab; a local Kubernetes cluster and an AWS free-tier account later. See `docs/how-to-use.md`.

## Rules of engagement
Attack only systems you own or platforms that grant permission. Never touch your employer's network, your ISP, or any public IP.
