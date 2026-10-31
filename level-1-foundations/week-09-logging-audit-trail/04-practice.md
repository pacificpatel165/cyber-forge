# Week 9 · Logging and the audit trail — Practice

> One sitting, ~30 min. A from-memory drill against the sample logs and the demo tools, then one optional reading set. Predict what each command will surface **before** you run it.

## Core drill — from memory, in the container (~25 min)

Start the box, `bash /lab/setup.sh`, `cp -r /lab/demo ~/demo && cd ~/demo`. Now, **without looking at the lab file**:

1. **Text log (syslog).** From `samples/auth.log`: find the **brute-force source IP** and how many failures it made, and list who used **sudo**.
2. **Structured log (journald).** From `samples/journald.json`: pull every **warning-or-worse** message (`PRIORITY <= 4`) as host + identifier + message.
3. **Kernel log (auditd).** From `samples/auditd.log`: list which **watched files** were written (by their key), and how many auth attempts **failed**.
4. **Forward.** Start `syslog_collector.py`, forward two events with `logger -n`, and confirm they landed in `~/collected.log`.
5. **Detect.** Generate `~/audit.jsonl` with `audit_log.py`, run `log_analyze.py`, and name the findings — and *why* each fired.
6. **Audit.** List the failures in the Part-D weak posture (local-only, no NTP, no auditd, secrets-in-logs, short retention) with a one-line fix each.

> **Done when:** you read the same incident in all three log formats, forwarded a log off-host, and produced findings you can explain.

<details><summary>Show model answers</summary>

### 1 · text log — `auth.log`

```bash
grep "Failed password" samples/auth.log | grep -oE 'from [0-9.]+' | sort | uniq -c   # -> 6 from 203.0.113.9
grep " sudo:" samples/auth.log | grep -oE 'sudo: +[a-z]+' | awk '{print $2}' | sort -u # -> admin, alice, bob
```
**6 failed logins from `203.0.113.9`** is the brute-force signature; the sudo users are **admin, alice, bob**. All five W's are present but unstructured — you had to carve them out with `grep`/`awk`, which is the friction structured logs remove.

### 2 · structured log — `journald`

```bash
jq -r 'select((.PRIORITY|tonumber) <= 4) | [._HOSTNAME, .SYSLOG_IDENTIFIER, .MESSAGE] | @tsv' samples/journald.json
```
Returns `nms01  usermod  add 'bob' to group 'sudo'` — the privilege change. One `jq` filter did it **because the journal has fields** (`PRIORITY`, `_HOSTNAME`), no fragile text matching. That's why SIEMs prefer structured input.

### 3 · kernel log — `auditd`

```bash
grep -oE 'key="[a-z-]+"' samples/auditd.log | sort | uniq -c   # identity, nacm-change, root-cmd (1 each)
grep -c 'res=failed' samples/auditd.log                        # 1
```
Three **watched-file / syscall** events — a write to `/etc/passwd` (`identity`), a write to the NACM config (`nacm-change`), and a root command (`root-cmd`) — plus **1** failed auth. `auditd` shows *which process, as which user, touched which file* — the tamper-evident detail `auth.log` can't give.

### 4 · forward

```bash
python3 ~/demo/syslog_collector.py &
logger -n 127.0.0.1 -P 5514 -d --rfc5424 "user=alice action=login outcome=success"
logger -n 127.0.0.1 -P 5514 -d --rfc5424 "user=admin action=login outcome=failure src=203.0.113.9"
cat ~/collected.log
```
The collector prints each line as it arrives and appends it to `~/collected.log`. **Why it matters:** the event now lives on a *second* host; an attacker on the sender can't erase it.

### 5 · detect

```bash
python3 ~/demo/audit_log.py        # wrote 12 events to ~/audit.jsonl
python3 ~/demo/log_analyze.py
```
Findings: **BRUTE-FORCE** (5 fails from `203.0.113.9` then a success → likely compromise), **PRIV-CHANGE** × 2 (`grant-role bob -> admin`, and `edit-config /nacm`), **OFF-HOURS** (`/nacm` edit at 23:47). Each is a *signal* — the off-hours edit might be a real emergency — ranked for a human. The `/nacm` ones are Week 8's "watch the access-control config", live.

### 6 · audit the weak posture

| Failure | One-line fix |
|---|---|
| logs local-only (no forwarding) | ship to a central SIEM over TLS in real time |
| clock not NTP-synced | enable NTP; log in UTC |
| `auditd` not installed | install it; watch `/etc/passwd`, `/etc/shadow`, config dirs |
| password written into logs | strip secrets — log the event, not the credential |
| 3-day retention | retain 90+ days on tamper-resistant storage |

</details>

## Optional reading (later, not required)

- `man 5 journald.conf`, `man 1 journalctl`, `man 8 auditctl`, `man 8 ausearch` — the real reference, on your Ubuntu host.
- **RFC 5424** (the syslog format) and the **Elastic Common Schema (ECS)** — how events are normalized to one shape.
- **MITRE ATT&CK T1070 — Indicator Removal** (log clearing) and the **auditd** sections of the **CIS Ubuntu Benchmark**.

**Rules of engagement:** parse only the sample files you were given, forward only to your own loopback collector, and run `auditd`/`journald` only on a host you own. Never collect from or audit a system you don't control.
