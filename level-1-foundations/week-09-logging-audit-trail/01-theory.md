# Week 9 · Logging and the audit trail — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Week 8 decided *what an identity may do*; this week is about **seeing what it actually did**. Logging is the memory of a system — the raw material for **detection, forensics, and accountability**. You'll learn what belongs in a good audit event, the three Linux logging systems (`journald`, `rsyslog`, `auditd`), why logs must be **forwarded** off the host, and how logs become **findings** — the on-ramp to Level 3 detection engineering, on the Elastic stack you already know.

---

## Contents

- [Abbreviations (quick reference)](#abbreviations-quick-reference)
- [Why logging is a security control](#why-logging-is-a-security-control)
- [The logging pipeline](#the-logging-pipeline)
- [What a good audit event captures](#what-a-good-audit-event-captures)
- [The three Linux logging systems](#the-three-linux-logging-systems)
- [Forwarding — why local logs aren't enough](#forwarding--why-local-logs-arent-enough)
- [From logs to detection](#from-logs-to-detection)
- [Integrity, time and retention](#integrity-time-and-retention)
- [What NOT to log](#what-not-to-log)
- [Your NETCONF / NMS tie-in](#your-netconf--nms-tie-in)
- [What's current vs broken (2026)](#whats-current-vs-broken-2026)
- [The through-line](#the-through-line)

---

## Abbreviations (quick reference)

Skim once, then refer back as the terms appear below.

| Term | Expands to | In one line |
|---|---|---|
| **Audit trail** | — | the ordered record of security-relevant actions on a system |
| **syslog** | System Logging Protocol | the classic log format/transport; **RFC 5424** is the modern version |
| **facility / severity** | — | syslog's category (auth, cron…) and level (emerg…debug) |
| **journald** | systemd journal daemon | structured, queryable local logs for systemd services |
| **rsyslog** | rocket-fast syslog | the common syslog daemon — writes `/var/log` and **forwards** logs |
| **auditd** | Linux Audit daemon | kernel-level audit trail: syscalls + file watches |
| **auditctl / ausearch / aureport** | — | configure audit rules / search / summarise the audit log |
| **journalctl** | — | the tool to query the journald journal |
| **SIEM** | Security Information and Event Management | the central store that ingests, searches and alerts on logs (Elastic, Splunk) |
| **SOC** | Security Operations Centre | the team/function that watches the SIEM and responds |
| **NTP** | Network Time Protocol | keeps clocks synced so events across hosts line up |
| **UTC** | Coordinated Universal Time | the timezone to log in, to avoid DST/offset confusion |
| **PII** | Personally Identifiable Information | personal data that must not leak into logs |
| **IOC** | Indicator of Compromise | an artefact (IP, hash, pattern) that signals an attack |
| **WORM** | Write Once, Read Many | append-only storage that resists log tampering |
| **Retention** | — | how long logs are kept before deletion |
| **Log forwarding** | — | shipping logs off the host to a central collector |
| **NMS** | Network Management System | your domain — the platform that manages network devices |

---

## Why logging is a security control

Every other control this course has covered — crypto, PKI, authentication, access control — *prevents* bad things. Logging is different: it's how you **know what happened**, during and after an event. It underpins three jobs:

- **Detection** — spotting an attack in progress (a brute-force burst, a privilege change). No logs, no alerts.
- **Forensics** — after an incident, reconstructing *who did what, when, from where*. No logs, no answers.
- **Accountability** — proving an action was (or wasn't) taken; the basis of audits and compliance.

The hard truth: **you cannot defend, detect, or investigate what you don't record.** A perfectly hardened host with no audit trail is a crime scene with no cameras. That's why logging sits at the foundation level — everything in Level 3 (detection engineering) is built on it.

## The logging pipeline

A log is only valuable if it completes a journey from the event to a human (or a rule) that acts on it. That journey has five stages:

![The logging pipeline — sources, local collect, forward, central store, detect and alert](img/log-pipeline.svg)

**Sources** emit events (sshd, sudo, auditd, your app/NACM). Each host **collects** them locally (journald, rsyslog, auditd). A forwarder **ships** them off the host to a **central store** (a SIEM like Elastic), where they're searchable, retained, and time-synced. Finally, **detection** rules run over the stream and raise **alerts**. A log that stops at stage 2 — local only — is just disk usage: invisible, and erasable by anyone who compromises the box. This week you build stages 2–3 live and preview stage 5.

## What a good audit event captures

Whatever the format, a useful security log answers the **five W's** for every action, plus the outcome:

![The five W's of a good audit event — who, what, when, where, outcome, plus a correlation id](img/five-ws.svg)

- **WHO** — the actor (`bob`, a service account, a `uid`).
- **WHAT** — the action *and* its object (`edit-config` on `/nacm`).
- **WHEN** — a trusted, synced timestamp (UTC, NTP).
- **WHERE** — the source (IP, host, terminal).
- **OUTCOME** — success, failure, or deny — often the most important field.

Add a **correlation id** so related events (a login, then the action it enabled) can be stitched into one story. Two non-negotiables round it out: **trusted time** (so events from many hosts line up — the whole point of central logging), and **no secrets** — never write a password, token, or key into a log. Record that an authentication *happened*, never the credential used.

## The three Linux logging systems

Linux has three overlapping logging systems, and they answer different questions. A well-run host uses all three:

![journald vs rsyslog vs auditd — what each system is for](img/linux-logging-stack.svg)

- **`journald`** (systemd's journal) — structured, richly-indexed local logs for services. You query it: `journalctl -u ssh -p warning`, `journalctl --since "1h ago"`, `journalctl -o json`. The default on modern Ubuntu; volatile unless you make it persistent.
- **`rsyslog` / syslog** — the classic plain-text lines in `/var/log` (`auth.log`, `syslog`) and the **forwarding workhorse** that ships logs host → collector. RFC 5424 is the wire format.
- **`auditd`** — the **kernel** audit trail. It records **syscalls** and **file watches** (`auditctl -w /etc/passwd -p wa -k identity`), separate from syslog and hard to erase — the tamper-evident answer to "who touched this file?". It needs a real host kernel, so you'll run it in Part E, on your Ubuntu host, not the container.

## Forwarding — why local logs aren't enough

If logs live only on the host that made them, they have a fatal weakness: **an attacker who compromises the host can delete them.** The first thing capable intruders do is clear `/var/log` to cover their tracks. Centralised logging defeats this — the moment an event is **forwarded** to a separate collector, erasing the local copy no longer erases the evidence. Forwarding also makes logs *useful*: one searchable place for the whole fleet, correlation across hosts, and a single point to run detections. This is why "ship logs off the box, in real time, over TLS" is a baseline control, and it's the live exercise this week (a "device" forwarding to a "collector").

## From logs to detection

Logs become security value when **rules** run over them and surface the few events worth a human's attention:

![From raw logs to a finding — parse, apply detection rules, produce a triage signal](img/detection-flow.svg)

The chain is: **collect → parse/normalize** (many formats → one shape with shared fields) **→ detection rules → a ranked signal** for an analyst. The rules are often simple and high-signal: *N failed logins from one IP* (brute force), *any privilege change or edit to the access-control config*, *a config change outside working hours*, *the same account from two far-apart places* (impossible travel). You'll run exactly these over a generated audit log in the lab. The discipline — carried from every week — is that these are **signals, not verdicts**: a late change may be a real emergency; the rule ranks what a human investigates. Formalising this as **detection-as-code** is the heart of Level 3.

## Integrity, time and retention

Three properties separate a real audit trail from a pile of text:

- **Integrity** — logs must resist tampering. Forwarding to an append-only / **WORM** store, and signing or hashing log batches, means a compromised host can't rewrite history.
- **Time** — every host **NTP-synced**, timestamps in **UTC**. Without synced clocks, cross-host correlation (and any timeline in an investigation) falls apart.
- **Retention** — keep logs long enough to matter. Breaches are often discovered **months** later; 30-day retention means a 90-day-old intrusion is invisible. Balance cost against how far back you may need to look (and any compliance mandate).

## What NOT to log

More logging isn't always better. Two categories must stay **out**:

- **Secrets** — passwords, tokens, API keys, session cookies, private keys. A log that captures the credential turns the log store into a second breach surface. Log the *event*, not the secret.
- **Unnecessary PII** — personal data beyond what the security purpose needs. Over-collection creates privacy and compliance liability. Log the `uid` or username, not a pile of personal detail.

The goal is **enough to detect and investigate, nothing that becomes a liability.**

## Your NETCONF / NMS tie-in

This is the evidence layer for everything you've built. On the management plane: forward **sshd/sudo** (operator logins), **auditd** watches on config files and `/etc/netconf`, and the **NACM decision log** from Week 8 (every permit/deny, every `/nacm` edit) to your **Elastic** SIEM — the exact stack you ran in production. Then the Level-3 detections write themselves: a `monitor` account issuing writes, a burst of `access-denied`, an off-hours change to a device or to `/nacm`, an operator logging in from a new country. Good authorization (Week 8) decides what's allowed; good logging (Week 9) proves what happened and catches what slips through.

## What's current vs broken (2026)

- **Collection:** structured logs (journald/JSON) + auditd file watches ✔ · scattered text no one parses ✘.
- **Forwarding:** real-time ship to a central SIEM over TLS ✔ · logs only on the host ✘.
- **Time:** every host NTP-synced, UTC timestamps ✔ · drifting local clocks ✘.
- **Content:** the 5 W's + outcome, **no secrets** ✔ · passwords/tokens written into logs ✘.
- **Retention:** kept long enough (and tamper-resistant) ✔ · rotated away in days, locally deletable ✘.

## The through-line

Prevention fails sometimes; logging is how you find out. The craft is: capture the **five W's** for every security-relevant action, with **trusted time** and **no secrets**; **forward** it off the host so it can't be erased; keep it **long enough** and **tamper-resistant**; then run **detections** that rank what a human investigates. In Level 2 you'll generate logs by *attacking* systems; in Level 3 you'll turn these detections into **detection-as-code** on Elastic and an LLM-assisted SOC. Master the audit trail here, and every later defence has eyes.
