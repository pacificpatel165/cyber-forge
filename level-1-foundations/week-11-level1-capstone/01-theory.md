# Week 11 · Level 1 capstone — harden one host, end to end — Brief

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> The capstone, Monday. This week is **not a new topic** — it's every lesson in Level 1 applied to a single Linux host that you **harden**, **audit**, and **write up** as your first portfolio repo. By the end you'll have `linux-hardening-lab` on GitHub: a host taken from insecure-by-default to defensible, with **before/after evidence**. That repo — not a certificate — is what shows a hiring manager you can do the work.

> **Where this runs.** The capstone hardens a **real, persistent Ubuntu VM** (your Week-1 lab VM), because hardening changes must survive a reboot — a disposable container can't be meaningfully hardened. The audit script also previews in a container, but the real work is on the VM.

---

## Contents

- [Abbreviations (quick reference)](#abbreviations-quick-reference)
- [What the capstone is](#what-the-capstone-is)
- [Defense in depth](#defense-in-depth)
- [The ten domains](#the-ten-domains)
- [Don't reinvent — benchmarks & tools](#dont-reinvent--benchmarks--tools)
- [The audit-driven loop](#the-audit-driven-loop)
- [The deliverable — a portfolio repo](#the-deliverable--a-portfolio-repo)
- [Your NETCONF / NMS tie-in](#your-netconf--nms-tie-in)
- [The through-line — end of Level 1](#the-through-line--end-of-level-1)

---

## Abbreviations (quick reference)

| Term | Expands to | In one line |
|---|---|---|
| **Hardening** | — | reducing a system's attack surface and weaknesses to a defensible baseline |
| **Defense in depth** | — | layered controls, so one failure is caught by the next |
| **Baseline** | — | the agreed secure configuration a host must meet |
| **CIS Benchmark** | Center for Internet Security | the industry-standard, consensus hardening checklist per OS |
| **Lynis** | — | an open-source host-audit tool that scores against hardening guidance |
| **Attack surface** | — | every point where the host can be reached or attacked (Week 10) |
| **Least privilege** | PoLP | grant the minimum access needed (Week 8) |
| **SUID / SGID** | Set User/Group ID | binaries that run as their owner — audited, minimized (Week 3) |
| **PAM** | Pluggable Authentication Modules | Linux's auth/password-policy framework |
| **sysctl** | — | runtime kernel parameters (networking, memory protections) |
| **UFW / nftables** | Uncomplicated Firewall / nftables | the host firewall that enforces default-deny |
| **auditd** | Linux Audit daemon | kernel audit trail: file watches + syscalls (Week 9) |
| **NTP / UTC** | Network Time Protocol / Coordinated Universal Time | synced, universal time for correlatable logs |
| **IaC** | Infrastructure as Code | config expressed as code (e.g. Ansible) — repeatable hardening |
| **Idempotent** | — | an operation you can re-run safely with the same result |

---

## What the capstone is

Ten weeks taught ten things in isolation. Real security is all of them, **on one machine, at once** — and the gaps between controls are where attackers live. The capstone forces the synthesis: you take a host and make every layer defensible, then **prove** it. Three deliverables:

1. **A hardened host** — your VM, taken domain by domain from default to defensible.
2. **An audit** — a repeatable, read-only score of its hardening state, run before and after.
3. **A write-up** — the `linux-hardening-lab` repo telling the story: problem → evidence → fix → proof.

It's the first time you operate as a security engineer rather than a student: not "I know about firewalls" but "here is a host I secured, and here's the before/after to prove it."

## Defense in depth

The organizing principle is **defense in depth**: no single control is enough, so you layer them such that a failure at one layer is caught by the next.

![Defense in depth — nested layers from data out to monitoring](img/defense-in-depth.svg)

Read it from the outside in: an attacker must breach the **perimeter** (firewall, minimal surface — Week 10), cross the **network/transport** (TLS, valid certs — Weeks 4–5), land on the **host** (patched, hardened kernel, least-privilege accounts — Week 3), defeat **identity & access** (strong auth, MFA, least privilege — Weeks 6–8), and only then reach the **data**. Wrapping all of it is **monitoring & audit** (Week 9) — so even a successful step is seen. Hardening means every layer is a real obstacle, not just the outer one.

## The ten domains

Concretely, the hardening maps the ten weeks onto ten domains of the host:

![The ten weeks mapped to the controls they become on the hardened host](img/capstone-map.svg)

Each week you learned becomes a **control** you now apply and verify: least-privilege accounts and SUID audit (W3), encrypted transport and valid certs (W4–5), strong auth secrets (W6), MFA and hardened sessions (W7), deny-by-default privilege (W8), auditd watches and forwarded logs (W9), minimal attack surface and scan detection (W10) — all planned against the threat model you'd draw first (W2), on the reproducible lab host you built (W1). The runbook (`02-lab.md`) walks every domain.

## Don't reinvent — benchmarks & tools

You're not inventing a hardening standard from scratch — mature ones exist, and using them is the professional move:

- **CIS Benchmarks** — the Center for Internet Security publishes a consensus, versioned hardening checklist for Ubuntu (and almost everything else). It's the industry reference for "what does hardened mean," item by item, with rationale.
- **Lynis** — an open-source auditing tool that scans a host against hardening guidance and produces a score and suggestions. (Our `harden_audit.sh` is a tiny, readable cousin — purpose-built to teach the ten domains; Lynis is the real tool for production.)

The skill the capstone builds is the **loop** these support: measure against a baseline, fix the gaps, measure again.

## The audit-driven loop

Hardening without measurement is guesswork. The capstone is **audit-driven**:

![The harden_audit.sh scorecard — ten domains, PASS/WARN/FAIL, a score to drive up](img/audit-scorecard.svg)

Run `harden_audit.sh` (read-only — it changes nothing) to get a **scorecard** across the ten domains: each **PASS / WARN / FAIL** with a one-line fix, and an overall score. **FAILs are open doors** — fix those first, then the WARNs, re-running after each change to watch the score climb. The **before** and **after** scorecards are the hard evidence in your write-up: not a claim that you hardened the host, but a measured, reproducible proof.

## The deliverable — a portfolio repo

Level 1's output is one GitHub repo, and it follows the shape every repo in this course uses:

![The linux-hardening-lab repo structure and its problem to proof narrative](img/portfolio-repo.svg)

`linux-hardening-lab/` holds the **runbook**, the **audit script**, and an `evidence/` folder with the before/after scorecards and scans; the **README** tells the story in eight beats — **Problem → Architecture → Attack/failure → Evidence → Detection → Fix → Tests → Write-up**. A hiring manager reading it sees not "I studied security" but "I took a host from a 46% audit score to 95%+, and here's the evidence." The `WRITEUP-TEMPLATE.md` in `demo/` is your starting `README`.

## Your NETCONF / NMS tie-in

A hardened host is the unit the whole management plane is built from. Every NMS node, every device-management microservice host, every collector runs on a Linux box that needs exactly this: minimal surface, least privilege, forwarded audit logs, patched and firewalled. The capstone is the per-host foundation under the architecture-level security you'll design at Level 5 for NetMind — and the audit loop you build here becomes the fleet-wide compliance scanning (CIS/Lynis at scale, then config-as-code with Ansible) that keeps hundreds of nodes to a baseline.

## The through-line — end of Level 1

You started ten weeks ago building a lab; you finish by securing a host across every layer and proving it. That arc — understand it, see it, break it, fix it, detect it, **write it up** — is the loop you'll repeat at every level, on bigger systems. Level 2 turns outward to networks, web and APIs (you'll *attack* to learn to defend); Level 3 to detection and response at scale; Levels 4–5 to cloud, Kubernetes, and security architecture. But it all stands on this: a person who can take one machine and make it defensible, measure it, and explain their choices. Finish the capstone, push the repo — and Level 1 is done.
