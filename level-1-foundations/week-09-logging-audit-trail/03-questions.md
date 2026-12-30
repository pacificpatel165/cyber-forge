# Week 9 · Logging and the audit trail — Questions

> Answer without looking first, then expand **Show … answers** under each level to check.

## 🟩 Basic (recall + understanding)

1. Name the three security jobs logging underpins.
2. What are the **five W's** a good audit event should capture, plus the one extra field that's often most important?
3. In one line each: what is `journald`, `rsyslog`, and `auditd` best for?
4. Why **forward** logs off the host that made them?
5. Name two things that must **never** go into a log.

<details><summary>🟩 Show Basic answers</summary>

1. **Detection** (spot an attack in progress), **forensics** (reconstruct what happened after), and **accountability** (prove who did what). You can't defend, detect, or investigate what you don't record.
2. **WHO** (actor), **WHAT** (action + object), **WHEN** (trusted timestamp), **WHERE** (source IP/host), and the **OUTCOME** (success/failure/deny) — outcome is often the most important. Plus a **correlation id** to stitch related events together.
3. **`journald`** — structured, queryable logs for systemd services (`journalctl`). **`rsyslog`** — classic `/var/log` text lines and the **forwarding** workhorse (host → collector). **`auditd`** — kernel-level, tamper-evident record of **syscalls and file watches** ("who touched this file?").
4. Because logs on the host that made them can be **deleted by whoever compromises that host** (clearing `/var/log` is step one for many intruders). Forwarding to a separate collector means erasing the local copy no longer erases the evidence — and puts all logs in one searchable place.
5. **Secrets** (passwords, tokens, keys — they'd make the log store a second breach surface) and **unnecessary PII**. Log that an auth *happened*, not the credential used.

</details>

## 🟦 Mid (apply + analyse)

1. Why is **trusted, synced time** essential for logging, and what breaks without it?
2. What can **`auditd`** tell you that `auth.log` **cannot**?
3. Give three **high-signal detections** you can run over an audit log, and what each catches.
4. What makes a detection a **"signal, not a verdict"**? Give a realistic false positive.

<details><summary>🟦 Show Mid answers</summary>

1. Central logging exists to **correlate events across many hosts** — "this login here, then that change there." If clocks drift (no NTP) or timezones differ, events can't be ordered, timelines in an investigation are unreliable, and "A happened before B" becomes unprovable. Log in **UTC**, keep every host **NTP-synced**.
2. `auth.log` records what applications *chose* to log (an ssh login, a sudo call). **`auditd`** records at the **kernel**: which process, as which user, **wrote a specific file** (`/etc/passwd`) or made a specific **syscall** — even for actions no application would voluntarily log. It's separate from syslog and hard to erase, so it answers "who touched this?" tamper-evidently.
3. **Brute force** — N failed logins from one source IP in a window (credential guessing). **Privilege change** — any role grant or edit to the access-control config (`/nacm`) (escalation / Week-8 tie-in). **Off-hours change** — a config change outside working hours (intruder or risky change). (Also: **impossible travel**, **access-denied bursts**.)
4. Detections rank what's **suspicious**, but suspicious isn't guilty — context a rule can't see may explain it. Example: an **off-hours config change** fires the rule, but it was a legitimate emergency change by an on-call engineer. The rule surfaces it; a **human** (or a Level-3 pipeline) decides. Treating signals as verdicts causes both false accusations and alert fatigue.

</details>

## 🟪 Advanced (design + evaluate — architect level)

1. Design the **logging/audit strategy** for the NetMind NMS: sources, forwarding, `auditd` watches, retention, what you feed Elastic, and which detections.
2. An attacker compromised a host and you suspect they **cleared the logs**. How does your design preserve the evidence, and how would you detect the clearing itself?
3. How do you choose **retention**, and what are the trade-offs against cost and privacy?
4. An auditor asks you to prove **only authorized operators changed device configs last quarter**. What must your logging have captured, end to end?

<details><summary>🟪 Show Advanced answers</summary>

1. **Sources:** sshd + sudo (operator access), `auditd` watches on `/etc/passwd`, `/etc/shadow`, `/etc/netconf` and config dirs, and the **NACM decision log** (every permit/deny + `/nacm` edit, Week 8). **Forwarding:** every host ships to **Elastic** in real time over **TLS** (rsyslog `@@collector:6514`); nothing security-relevant lives only locally. **Structure:** emit app/NACM events as JSON with the five W's; normalize to a shared schema (ECS) at ingest. **Time:** all hosts NTP-synced, UTC. **Retention:** 90+ days hot, longer cold, on tamper-resistant storage. **Detections:** brute force, privilege change, any `/nacm` edit, out-of-role writes (a `monitor` writing), off-hours config changes, impossible travel, `access-denied` bursts. Net: the authorization decisions from Week 8 become a monitored, forwarded, retained evidence stream.
2. **Preserve:** because logs are **forwarded in real time** to a separate SIEM the host can't reach back into, the evidence already left the box before the attacker cleared `/var/log` — the central copy survives. Append-only/WORM storage on the collector stops rewriting history. **Detect the clearing:** the *absence* of expected logs is itself a signal — `auditd` can watch the log files/`journald` for truncation, a sudden **gap** in a host's normally-steady log stream alerts, and clearing commands (`rm`/`truncate` on `/var/log`, `journalctl --rotate/--vacuum`, stopping `auditd`) are themselves logged and forwarded before they take effect. (This is MITRE ATT&CK **T1070 Indicator Removal** — a monitored technique.)
3. **Retention** is driven by *how late breaches are found* (often months → favour longer), **compliance mandates** (some require 1 year), **cost** (storage + indexing grows with volume and time → tiered hot/warm/cold), and **privacy** (keeping PII longer is more liability, and some regulations *cap* retention). Resolve it by: forward everything, keep security-relevant logs long (90+ days hot, 1 year cold), **minimize PII at source** so long retention is safe, and document the policy. The trade-off is real — you balance "could I investigate a 6-month-old intrusion?" against storage spend and data-minimization duty.
4. End to end you'd need: **authentication** records (which operator logged in, when, from where — sshd/OIDC), tied by identity to **authorization** records (the **NACM permit** for each `edit-config`, Week 8), tied to the **actual change** (an `auditd`/config-management record of the device config write), all with **trusted synced time**, **forwarded and retained** for the full quarter on **tamper-resistant** storage, and **no gaps**. Then you can show, per change: an authorized operator authenticated, was permitted by policy, and made exactly that change — and that no change lacks that chain. Missing any link (no auth log, no NACM log, local-only/short retention) and the proof collapses.

</details>
