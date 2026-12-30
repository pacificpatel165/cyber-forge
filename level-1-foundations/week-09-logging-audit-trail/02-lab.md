# Week 9 · Logging and the audit trail — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker. Part E uses your own Ubuntu host with sudo.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> Parts A–D run in a throwaway Ubuntu container and **always work** — you read real log formats from sample files, run **live log forwarding** (a "device" → a "collector"), and turn an audit log into **findings**. Part E is the real thing on **your own Ubuntu host**: `journald` and `auditd`, which can't run in the container. Everything is local; nothing touches a system you don't own.

![The logging pipeline — this week builds stages 2-3 live and previews stage 5](img/log-pipeline.svg)

---

## Contents

- [How to read this lab](#how-to-read-this-lab)
- [Set up the box](#set-up-the-box)
- [Part A — Basic (Tue): read the real log formats (~20 min)](#part-a--basic-tue-read-the-real-log-formats-20-min)
- [Part B — Intermediate (Wed): forward logs to a collector (~25 min)](#part-b--intermediate-wed-forward-logs-to-a-collector-25-min)
- [Part C — Advanced (Thu): structured audit events + detection (~30 min)](#part-c--advanced-thu-structured-audit-events--detection-30-min)
- [Part D — Detect & fix (Fri): audit a weak logging posture (~15 min)](#part-d--detect--fix-fri-audit-a-weak-logging-posture-15-min)
- [Part E — On your real Ubuntu host: journald + auditd](#part-e--on-your-real-ubuntu-host-journald--auditd)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab

Each step carries a **where-it-runs** banner — **In the container** (Parts A–D) or **On your host** (Part E) — plus a short *what it does / what you should see / why*. Parts A–D are a chain you can run top to bottom in the disposable box. Part E is separate: real `journald`/`auditd` commands to run in your own Ubuntu, because the kernel audit subsystem and systemd don't exist in the container.

**Legal line:** every command here touches only the sample files you were given, loopback (`127.0.0.1`), or your own host. Never point log collection or `auditd` at a system you don't own.

---

## Set up the box

> **Fastest path** — from your WSL repo:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-09-logging-audit-trail
> bash start-lab.sh
> ```
>
> Then inside the container:

```bash
bash /lab/setup.sh                 # rsyslog, python3, jq
cp -r /lab/demo ~/demo && cd ~/demo
ls samples/                        # auth.log, auditd.log, journald.json to parse
```

The `demo/` folder holds `syslog_collector.py` (a central collector), `audit_log.py` (emits structured events), `log_analyze.py` (turns them into findings), and `samples/` with real `auth.log`, `auditd.log`, and `journald.json` excerpts.

---

## Part A — Basic (Tue): read the real log formats (~20 min)

**Where it runs: in the container.** Before generating logs, learn to *read* the three formats you'll meet on any Linux host. The samples are real excerpts from a managed-device host (`nms01`) — the same story told three ways.

### A1 · the classic text log — `/var/log/auth.log` (syslog)

```bash
# the five W's are all here, just unstructured: timestamp, host, process[pid]: message
sed -n '1,4p' samples/auth.log
# find the attack: count failed SSH logins, grouped by source IP
grep "Failed password" samples/auth.log | grep -oE 'from [0-9.]+' | sort | uniq -c
# who used sudo (privilege use)?
grep " sudo:" samples/auth.log | grep -oE 'sudo: +[a-z]+' | awk '{print $2}' | sort -u
```

**What you should see:**

```
      6 from 203.0.113.9
alice
admin
bob
```

**Why:** six failed logins from one IP is a **brute-force** signature, and the sudo lines show who escalated. This is the raw material — readable, but you had to `grep`/`awk` it into shape. That friction is exactly why structured logging (Part C) exists.

### A2 · live local logging — make your own log line

**Where it runs: in the container.** (On a real host, skip starting `rsyslogd` — see the note below.)

```bash
rsyslogd 2>/dev/null                          # start the local syslog daemon (container only)
logger -p auth.info "cyberforge: alice logged in from 10.0.0.5"
tail -n1 /var/log/auth.log                     # auth.* events land HERE, not in /var/log/syslog
```

**What you should see:** your line in **`/var/log/auth.log`**:

```
Nov  1 14:58:47 <host> root: cyberforge: alice logged in from 10.0.0.5
```

**Why auth.log and not syslog — the key lesson:** you tagged the message **`auth.info`** — the **auth facility** (see the deep-dive on facility + severity). Debian/Ubuntu's default rsyslog config (`/etc/rsyslog.d/50-default.conf`) routes `auth,authpriv.*` to **`/var/log/auth.log`** and *excludes* them from `/var/log/syslog` (the `auth,authpriv.none` in its syslog rule). So a plain `logger "hi"` (facility `user`) would land in `/var/log/syslog`, but an **auth** event goes to **auth.log** — the very file Part A's sample came from. Try both and watch where each lands. `rsyslogd` received your message over `/dev/log` and routed it by facility — the stage-2 "local collect" from the pipeline diagram.

> **Heads-up — two things you'll see (both expected):**
> - In the container, `rsyslogd` prints `imklog: cannot open kernel log (/proc/kmsg): Operation not permitted` — the kernel-log *reader* module can't run in an unprivileged container. **Harmless:** rsyslog still receives and routes your `logger` messages (that's why the `2>/dev/null` above just hides the noise).
> - **On a real Ubuntu host, do NOT run `rsyslogd`** — it's already running as a systemd service, so a second copy errors with `pidfile '/run/rsyslogd.pid' ... already exist`. Just run the `logger` line and `tail /var/log/auth.log`. Confirm the service is up with `systemctl status rsyslog` (there is no `sudo` in the lab container, but you'll use it on the host).

### A3 · the structured journal — `journald` (read the sample)

```bash
# journald stores rich FIELDS, not just text. Here's a journalctl -o json export:
jq -r 'select((.PRIORITY|tonumber) <= 4) | [._HOSTNAME, .SYSLOG_IDENTIFIER, .MESSAGE] | @tsv' samples/journald.json
```

**What you should see:**

```
nms01	usermod	add 'bob' to group 'sudo'
```

**Why:** because the journal is **structured**, one `jq` filter pulled every warning-or-worse event (`PRIORITY <= 4`) with just the fields you want — no fragile text parsing. That's the payoff of `journald`/JSON, and why SIEMs prefer structured input. You'll run real `journalctl` in Part E.

---

## Part B — Intermediate (Wed): forward logs to a collector (~25 min)

**Where it runs: in the container.** A log on the host that made it can be deleted by whoever compromises that host. The fix is **forwarding** — ship events to a separate collector in real time. You'll play both tiers: a **device** sending, and a **collector** receiving.

### B1 · start the collector (the "central store")

```bash
python3 ~/demo/syslog_collector.py &        # listens on 127.0.0.1:5514 (UDP), writes ~/collected.log
```

**What it does:** stands in for your Elastic/Splunk/syslog server — it receives syslog messages over the network and appends them to `~/collected.log`, printing each as it arrives.

### B2 · forward a log line from the "device"

```bash
logger -n 127.0.0.1 -P 5514 -d --rfc5424 "user=alice action=login outcome=success"
logger -n 127.0.0.1 -P 5514 -d --rfc5424 "user=admin action=login outcome=failure src=203.0.113.9"
```

**What you should see** (printed by the collector):

```
[17:13:02] collector <- <13>1 2026-11-02T17:13:02.7+00:00 nms01 root - - [timeQuality ...] user=alice action=login outcome=success
```

**Why:** `logger -n host -P port` sends the event **over the network** as RFC 5424 syslog instead of to the local file — the stage-3 "forward" arrow. The collector wrote it to `~/collected.log`, where an attacker on the *device* can't erase it. Check it: `cat ~/collected.log`.

### B3 · the one-line config for real forwarding

```bash
# in a real /etc/rsyslog.conf, forwarding every log to a collector over TLS is one line:
echo '*.*  @@logs.example.com:6514'          # @@ = TCP (one @ = UDP); 6514 = syslog-over-TLS
```

**Why it matters:** that single rule turns a standalone host into one that can't hide a breach by wiping `/var/log`. **Heads-up:** this `echo` just *shows* the line — don't point it at a real server; in Part E you'll see where it lives.

---

## Part C — Advanced (Thu): structured audit events + detection (~30 min)

**Where it runs: in the container.** Now the payoff: emit **structured** audit events (the five W's as JSON), then run **detections** over them — a direct preview of Level-3 detection engineering, tied to Week 8's access control.

### C1 · generate a day of structured audit events

```bash
python3 ~/demo/audit_log.py                  # writes ~/audit.jsonl
head -3 ~/audit.jsonl
```

**What you should see:**

```
wrote 12 audit events to /root/audit.jsonl
{"ts": "2026-11-02T09:02:00", "actor": "alice", "action": "login", "target": "console", "outcome": "success", "source_ip": "10.0.0.5", "corr_id": "evt-0001"}
```

**Why:** each line is one event carrying all five W's **as named fields** (`actor`, `action`, `target`, `outcome`, `source_ip`) plus a `corr_id`. Compare the effort to Part A's `grep`/`awk` — here a rule can just read `e["outcome"]`. Open the emitter to see the shape: `cat ~/demo/audit_log.py`.

### C2 · turn the log into findings

```bash
python3 ~/demo/log_analyze.py                # reads ~/audit.jsonl, runs three detections
```

**What you should see:**

```
analysed 12 events from /root/audit.jsonl

  BRUTE-FORCE   5 failed logins from 203.0.113.9 then a SUCCESS (likely compromise)
  PRIV-CHANGE   admin grant-role bob -> admin  (success, 2026-11-02T11:06:00)
  PRIV-CHANGE   bob edit-config /nacm  (success, 2026-11-02T23:47:00)
  OFF-HOURS     bob edit-config /nacm at 23:47 (outside 09:00-18:00)
```

**Why each fired:**
- **BRUTE-FORCE** — five+ failed logins from one IP, *then a success* — the classic "they finally guessed it" pattern. The threshold is one line in `log_analyze.py` (`FAIL_THRESHOLD`).
- **PRIV-CHANGE** — any `grant-role` or any touch of `/nacm` is rare and high-stakes, so it's always surfaced (this is Week 8's "watch the access-control config", live).
- **OFF-HOURS** — a config change at 23:47, outside working hours — benign or an intruder, but always worth a look.

These are **signals, not verdicts** — the off-hours edit could be a real emergency change. The rule ranks it for a human. That's detection-as-code in miniature.

### C3 · tune a detection

```bash
# make the brute-force rule stricter, then re-run — fewer/no findings
sed -i 's/FAIL_THRESHOLD = 5/FAIL_THRESHOLD = 8/' ~/demo/log_analyze.py
python3 ~/demo/log_analyze.py | grep -c BRUTE-FORCE      # now 0 (only 6 fails occurred)
```

**Why:** detections are **tunable trade-offs** — too sensitive and analysts drown in false positives; too loose and real attacks slip through. Picking thresholds *is* the craft of detection engineering.

---

## Part D — Detect & fix (Fri): audit a weak logging posture (~15 min)

**Where it runs: reasoning (+ the container).** You're handed a host's logging setup. Find what makes it useless in an incident.

> **The setup under review:** logs are written to `/var/log` **only** (no forwarding); the clock is **not** NTP-synced; `auditd` is **not installed**; the app logs the **full login POST body** (including the password); and logs rotate away after **3 days**.

List the failures and their impact, then write the finding.

**The four failures:**
1. **Local-only logs** — an attacker who roots the box deletes `/var/log` and the evidence is gone. *Fix: forward to a central collector in real time (Part B).*
2. **No time sync** — timestamps can't be trusted or correlated across hosts; any incident timeline is unreliable. *Fix: NTP, UTC.*
3. **No auditd** — no record of who touched config files or ran privileged syscalls. *Fix: `auditd` with file watches (Part E).*
4. **Secrets in logs** — the password is now in the log store, so the logs are a **second breach surface**. *Fix: never log credentials — log that an auth occurred, not the secret.*
5. **3-day retention** — a breach found a week later is uninvestigable. *Fix: retain weeks–months, tamper-resistant.*

**Model finding:**
> **Inadequate, untrustworthy, and oversharing audit logging (Severity: High).** Host logs are stored **locally only** with **no forwarding**, clocks are **not NTP-synced**, `auditd` is **absent**, the application writes **plaintext passwords** into logs, and retention is **3 days**. **Impact:** an attacker who compromises the host erases all evidence; without synced time no cross-host timeline is possible; file/privilege actions are unrecorded; the log store itself leaks credentials; and any slow-burn intrusion is gone before it's noticed — detection, forensics, and accountability all fail. **Fix:** forward all logs to a central SIEM over TLS in real time; enable NTP and log in UTC; install `auditd` with watches on `/etc/passwd`, `/etc/shadow`, and config dirs; strip secrets from application logs; retain 90+ days on tamper-resistant storage. **Verify:** kill `/var/log` on the host and confirm events still exist centrally; grep the log store for known test credentials and find none; `ausearch -k identity` returns file-write records.

---

## Part E — On your real Ubuntu host: journald + auditd

**Where it runs: on your own Ubuntu host (WSL2 with systemd, or your Week-1 lab VM) — NOT the container.** These are the real tools. Run them in your normal Ubuntu shell with `sudo`. `auditd` needs a kernel with audit support — your lab **VM** is the safest bet; stock **WSL2** may report "audit support not in kernel", which is itself worth seeing.

### E1 · journald for real — query the live journal

```bash
journalctl -u ssh.service --since "today"          # one service's logs
journalctl -p err -b                                # errors since this boot (-p = priority)
journalctl _UID=1000 -o short-iso                   # everything a given user's processes logged
journalctl -o json --since "10 min ago" | jq -r '.MESSAGE'   # structured output, piped to jq
sudo journalctl --disk-usage                        # how big is the journal
```

Make the journal **persistent** (survive reboots — off by default on some installs):

```bash
sudo mkdir -p /var/log/journal
sudo systemctl restart systemd-journald
sudo journalctl --vacuum-time=30d                   # keep 30 days, drop older
```

### E2 · auditd for real — watch who touches what

```bash
sudo apt-get install -y auditd                      # the daemon + auditctl/ausearch/aureport
# watch the identity files and a config dir (w=write, a=attribute change), tag with a key:
sudo auditctl -w /etc/passwd  -p wa -k identity
sudo auditctl -w /etc/shadow  -p wa -k identity
sudo auditctl -w /etc/netconf -p wa -k nacm-change
# audit every root-run command (execve as euid 0):
sudo auditctl -a always,exit -F arch=b64 -S execve -F euid=0 -k root-cmd
sudo auditctl -l                                    # list active rules
```

Now **generate** an event and **find** it:

```bash
sudo useradd auditest                               # this writes /etc/passwd -> trips 'identity'
sudo ausearch -k identity -i | tail -20             # -i = interpret ids/times to names
sudo aureport -au                                   # authentication report (summary)
sudo userdel auditest                               # clean up
```

**What you should see:** `ausearch -k identity` returns `type=SYSCALL`/`type=PATH` records showing **which process, as which user, modified `/etc/passwd`** — the tamper-evident "who-did-it" that syslog alone can't give you. Compare these live records with `samples/auditd.log` from Part A; they're the same shape.

> To persist audit rules across reboots, put them in `/etc/audit/rules.d/*.rules` and `sudo systemctl restart auditd`. To make the rules **immutable** until reboot (so an intruder can't unload them), end with `-e 2`.

---

## What "good" looks like this week

- You read the same event in **three formats** — `auth.log` (text), `journald` (JSON), `auditd` (kernel) — and can say what each is best for.
- You ran **live forwarding** (device → collector) and can explain why local-only logs are a liability.
- You generated **structured audit events** and turned them into **findings** with `log_analyze.py`, naming why each detection fired.
- You audited a weak logging posture and wrote the finding: local-only + no NTP + no auditd + secrets-in-logs + short retention.
- On your **real host**, you queried `journald` and set an `auditd` watch that caught a write to `/etc/passwd`.
