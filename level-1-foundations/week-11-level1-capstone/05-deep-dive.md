# Week 11 · Level 1 capstone — Deep dive

> One sitting, ~40 min. Beyond the hand-hardening you just did — the standards that define "hardened," the leap to **config-as-code**, the controls that come next, and how to present this repo so it gets you hired. Links are **optional**.

## Standards — what "hardened" officially means

Your `harden_audit.sh` taught the ten domains, but production hardening references a **standard**, and knowing them is a professional marker:

- **CIS Benchmarks** — the Center for Internet Security's consensus hardening guides, one per OS/product, each item numbered with a rationale, an audit command, and a remediation. "CIS Level 1" is a sensible baseline; "Level 2" is stricter (for high-security environments). The tooling (**CIS-CAT**) scores a host against the benchmark.
- **DISA STIGs** — the US DoD's equivalent, even stricter, common in government/defence work.
- **Lynis** — an open-source auditor that scans against hardening guidance and gives a **hardening index**. It's the real-world cousin of this week's script — run it and compare; where it finds more than your script did is your next reading.

The capstone skill isn't memorizing items — it's the **loop**: pick a baseline, measure against it, close gaps, re-measure.

## From hand-hardening to config-as-code

Hardening one host by hand is a learning exercise; hardening *correctly and repeatably* is an engineering one. Three problems with hand-hardening at any scale:

- **It doesn't repeat** — the next host needs the same 40 commands, error-prone by hand.
- **It drifts** — someone changes a setting, and the host silently falls below baseline.
- **It isn't reviewable** — "what exactly is our baseline?" has no single answer.

**Config-as-code** solves all three. An **Ansible** playbook expresses the baseline as **idempotent** tasks (safe to re-run; each ensures a desired state), applied to every host from an inventory. Now the baseline *is* the code — version-controlled, peer-reviewed, and re-applied on a schedule so **drift self-corrects**. Turning your runbook into a playbook is the single highest-value thing you can add to the repo, because it demonstrates the jump from "I secured a host" to "I can secure a fleet." (Automation is a visible spine of this whole course for exactly this reason.)

## The controls that come next

This week's baseline is the foundation; a few controls build on it and are worth knowing:

- **fail2ban** — watches logs and **auto-bans** IPs after repeated failures. It turns the Week-9 brute-force *detection* into automated *response* — a first taste of SOAR (security orchestration & automated response).
- **AppArmor / SELinux** — **Mandatory Access Control** (Week 8's MAC): the kernel confines each program to a profile of what it may touch, so even a compromised service can't roam. Ubuntu ships AppArmor; confirm it's enforcing and profile your key services.
- **Immutable infrastructure** — instead of patching long-lived hosts, rebuild from a hardened **golden image** on every change. A host that's never modified in place can't drift or accumulate attacker persistence. This is where hardening meets cloud (Level 4).
- **Secrets management** — the capstone keeps secrets out of logs and config; the next step is a vault (so no secret lives in a file or a repo at all).

## The AI/ML angle — hardening and audit at machine speed

Hardening is being augmented, not replaced, by AI — and your differentiator is judgment over both:

- **AI-assisted audit & remediation** — models can read a config, flag deviations from a benchmark, and draft the fix (even the Ansible task). This compresses the audit loop, but the **judgment** — is this WARN an acceptable risk for *this* host's role? — stays human. A blindly-applied AI fix can break a service or create a false sense of done.
- **Drift and anomaly detection** — feeding per-host audit scores and config states into Elastic (your stack) lets a model flag a host that **suddenly** drifts or behaves unlike its peers — baseline-relative, not threshold-based. This is UEBA (Week 9) applied to configuration.
- **The honest caveat** — the same discipline as every week: AI **ranks and drafts**; a human **decides and verifies**. A hardening score — human- or AI-produced — is a floor to maintain, never a claim that the host is "secure."

## Presenting the repo — what gets you hired

The `linux-hardening-lab` repo is your Level-1 artifact, and how you present it matters as much as the hardening:

- **Lead with evidence.** The README's before/after audit scores and scans are the hook — a reviewer sees measured improvement in ten seconds.
- **Explain the *why*, not just the *what*.** "I set `rp_filter=1`" is a command; "I enabled reverse-path filtering to blunt IP spoofing, which matters because this host faces a semi-trusted device network" is an engineer. Every control ties to a threat.
- **Show the loop.** Problem → Evidence → Fix → Proof is the story; the eight-beat README makes it legible.
- **Own the gaps.** A documented, justified remaining WARN shows judgment; a hidden one shows carelessness. Interviewers probe exactly here.
- **The Ansible playbook** (if you did it) is the differentiator — it says "repeatable, fleet-scale," which is what a hiring manager actually needs.

This is the template for every level's repo: `secure-fastapi-lab` (L2), `mini-soc` (L3), `k8s-security-lab` (L4), and the `netmind-secure` capstone (L5). Nail the shape here.

## Your NETCONF / NMS tie-in

A hardened host is the atom of the secure NMS. Every management node, collector, and microservice host needs exactly this baseline — and at fleet scale, your hand-runbook becomes an **Ansible-enforced baseline** with **Lynis/CIS scores shipped to Elastic** for continuous compliance. The capstone is the per-host layer beneath the Level-5 architecture work on NetMind: zero-trust and segmentation assume each host is already hardened. The audit-driven loop you built here — measure, fix, re-measure, alert on drift — is how you keep hundreds of nodes defensible, not just one.

## Optional links (follow on a revisit)
- **CIS Benchmarks** (Ubuntu Linux) and **CIS-CAT** · **DISA STIGs** · **Lynis** (`lynis audit system`).
- **Ubuntu Security** guide and **ANSSI / NSA** Linux hardening guides.
- **Ansible** — and the community hardening roles (e.g. `devsec.hardening`).
- **fail2ban**, **AppArmor** (`aa-status`), and the **Ubuntu AppArmor** docs.
- Your own earlier weeks — this capstone is their index; revisit any domain's week for the depth behind the runbook step.
