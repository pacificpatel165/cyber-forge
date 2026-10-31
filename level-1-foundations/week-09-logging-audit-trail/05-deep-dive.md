# Week 9 · Logging and the audit trail — Deep dive

> One sitting, ~40 min. The mechanism under the lab — how syslog, journald and auditd actually encode an event — then log integrity, normalization, and the AI/ML detection angle that this whole week sets up. Links are **optional**.

## syslog, decoded — facility, severity, and the PRI

A syslog line isn't just text; it starts with a number that encodes **what** emitted it and **how urgent** it is. That `<13>` you saw the collector print is the **PRI** value: `PRI = facility × 8 + severity`. **Facility** is the source category (0=kern, 4=auth, 10=authpriv, 16–23=local0–7 for your own apps); **severity** is 0=emergency … 7=debug. So `<13>` = facility 1 (user) × 8 + severity 5 (notice). This is why you can filter "all auth failures at warning or worse" across a whole fleet with one rule — the metadata is in the line. **RFC 5424** (the modern format, the `--rfc5424` you used) adds a structured header: version, ISO-8601 timestamp, hostname, app-name, PID, msg-id, and **structured data** elements — a half-step toward the fully-structured world of journald.

## journald — why structure beats grep

`journald` stores logs as a **binary, indexed journal** of key–value records, not text lines. Every entry carries **trusted fields** the kernel/systemd attach and the process *cannot* forge: `_UID`, `_PID`, `_SYSTEMD_UNIT`, `_BOOT_ID`, plus the app's own fields. That's why `journalctl -u ssh -p warning` or `journalctl _UID=1000` is exact and fast where `grep` on text is fragile — you query *fields*, not patterns. Trade-offs to know: the journal is **volatile by default** (lives in `/run`, lost on reboot) until you create `/var/log/journal` to make it persistent; and it can **forward to syslog** (`ForwardToSyslog=yes`) so rsyslog can still centralize it. The lesson that generalizes: **structure at the source** (emit JSON with named fields, as `audit_log.py` does) is what makes everything downstream — search, correlation, detection — cheap.

## auditd — the kernel's tamper-evident trail

`auditd` is a different beast: it hooks the **kernel audit subsystem**, below userspace, so it records actions no application would voluntarily log. Two rule types:

- **File watches** — `auditctl -w /etc/passwd -p wa -k identity` fires on **w**rite or **a**ttribute change to that path, tagged with a searchable **key**. This is "who touched this file?".
- **Syscall rules** — `auditctl -a always,exit -F arch=b64 -S execve -F euid=0 -k root-cmd` records every `execve` run as root. This is "what did privileged processes do?".

You search by key (`ausearch -k identity -i`) and summarize (`aureport`). Two properties make it security-grade: records are **separate from syslog** and harder to tamper with, and the rule set can be made **immutable until reboot** with `-e 2`, so an intruder who gains root still can't quietly unload the watches. The cost is volume and a learning curve — which is why you watch *specific* high-value paths (identity files, config dirs, `/etc/netconf`), not everything.

## Log integrity — the attacker who clears the logs

Clearing logs to hide an intrusion is a named, catalogued technique: **MITRE ATT&CK T1070, Indicator Removal**. It's step one for a careful attacker, which means **local logs are inherently untrustworthy after a compromise** — the box can't be trusted to report on its own breach. Three layers defend the trail:

1. **Forward in real time** — the event reaches the collector *before* the attacker can delete the local copy. This is the single most important control, and the one you built this week.
2. **Append-only / WORM storage** on the collector, optionally with **hashed/signed batches**, so history can't be rewritten even there.
3. **Detect the removal itself** — a sudden **gap** in a host's normally-steady stream, or the forwarded record of the `rm`/`truncate`/`journalctl --vacuum`/`systemctl stop auditd` command, is a high-signal alert. Absence of expected logs is a signal.

## Normalization — one shape for many sources

Your fleet emits auth.log text, journald JSON, auditd records, app JSON — all different. A SIEM makes them useful by **normalizing** them at ingest into one schema, so a single detection works across all of them. Elastic's is the **Elastic Common Schema (ECS)** — canonical field names like `user.name`, `source.ip`, `event.action`, `event.outcome`. Your `audit_log.py` already emits ECS-shaped fields (`actor`→`user.name`, `source_ip`→`source.ip`, `outcome`→`event.outcome`), which is why the detections were so short: normalize once, and every rule reads the same fields regardless of where the event came from.

## The AI/ML angle — from logs to an agentic SOC

This week is the foundation the whole Level-3 detection track stands on, and it's your sharpest differentiator (Elastic + Python + AI in one person):

- **Detection-as-code** — detections are versioned, tested rules (exactly `log_analyze.py`, grown up): defined in code/Sigma, run over the stream, reviewed in PRs. Thresholds are tunable trade-offs between miss rate and false-positive load.
- **UEBA (User and Entity Behaviour Analytics)** — instead of fixed thresholds, **baseline each entity's normal** (alice usually logs in 9–6 from APAC, touches `/devices` not `/nacm`) and score **deviations**. This catches the novel attack a static rule misses — and needs the clean, structured, retained logs this week is about.
- **LLM-assisted triage** — the hard problem isn't raising alerts, it's **alert fatigue**: analysts drowning in signals. An LLM agent that enriches an alert (pulls the related events by `corr_id`, checks the IP's history, summarizes "5 fails then success from a new ASN, then a `/nacm` edit"), ranks it, and proposes a detection is the agentic-SOC build in Level 3. It works only on well-structured, correlated logs.

**The honest caveat, one more time:** models and rules produce **signals, not verdicts**. The goal of good logging and good detection is to put the *right few* events in front of a human, with enough context to decide fast — not to automate the judgment away.

## Your NETCONF / NMS tie-in

Logging is the evidence layer for the whole management plane you've been securing. Forward **operator auth** (sshd/OIDC), **`auditd` watches** on `/etc/netconf` and identity files, and the **NACM permit/deny stream** (Week 8) into **Elastic**. Normalize to ECS so one rule set covers devices, services, and the NMS itself. Then the detections you previewed here become production monitoring: out-of-role writes, `access-denied` bursts, any `/nacm` edit, off-hours or impossible-travel config changes. Week 8 decided *what's allowed*; Week 9 *records and watches what happened* — together they turn the NMS from a soft target into an observable, accountable system.

## Optional links (follow on a revisit)
- **RFC 5424** (syslog) · `man 5 journald.conf` · `man 8 auditctl` / `ausearch` / `aureport`.
- **Elastic Common Schema (ECS)** — the normalization target; and **Sigma** — portable detection rules.
- **MITRE ATT&CK T1070** (Indicator Removal) and **TA0005** (Defense Evasion).
- **CIS Ubuntu Linux Benchmark** — the `auditd`/logging hardening section.
- **OWASP Logging Cheat Sheet** — what to log and what to keep out.
