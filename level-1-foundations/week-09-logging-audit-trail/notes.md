# Week 9 · Logging and the audit trail — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### The five W's of a good audit event (+ 2 extras)
- WHO / WHAT / WHEN / WHERE / OUTCOME —
- plus:


### journald vs rsyslog vs auditd (one line each)
- journald —
- rsyslog —
- auditd —


### Why forward logs off the host (one sentence)


### Two things that must NEVER go in a log


### What broke / gotchas (mine)


### Follow-ups / questions for next week (attacker methodology & recon)


---

# Glossary — abbreviations & keywords

Quick lookup for every term this week throws at you.

| Term | Meaning |
|---|---|
| **Audit trail** | the ordered record of security-relevant actions on a system |
| **syslog** | the classic log format/transport; **RFC 5424** is the modern version |
| **PRI** | the `<n>` at the start of a syslog line: `facility × 8 + severity` |
| **facility** | syslog source category (kern, auth, authpriv, local0-7, ...) |
| **severity** | syslog level 0=emerg ... 7=debug |
| **journald** | systemd's structured, queryable local journal |
| **journalctl** | the tool to query journald (`-u` unit, `-p` priority, `-o json`) |
| **rsyslog** | the common syslog daemon — writes /var/log and **forwards** logs |
| **auditd** | the Linux kernel audit daemon (syscalls + file watches) |
| **auditctl** | configure audit rules (`-w` watch, `-a` syscall, `-k` key, `-e 2` immutable) |
| **ausearch / aureport** | search the audit log by key / print summary reports |
| **file watch** | `auditctl -w PATH -p wa -k KEY` — fire on write/attr-change to a file |
| **key** | a searchable tag on an audit rule (`-k identity`) |
| **SIEM** | central store that ingests, searches and alerts on logs (Elastic, Splunk) |
| **SOC** | the team/function that watches the SIEM and responds |
| **log forwarding** | shipping logs off the host to a central collector (survives host wipe) |
| **NTP** | Network Time Protocol — keeps clocks synced so events line up |
| **UTC** | the timezone to log in, to avoid DST/offset confusion |
| **retention** | how long logs are kept before deletion |
| **WORM** | Write Once Read Many — append-only storage that resists tampering |
| **PII** | personal data that must not leak into logs |
| **IOC** | Indicator of Compromise (an IP, hash, or pattern signalling an attack) |
| **ECS** | Elastic Common Schema — canonical field names (`user.name`, `source.ip`, `event.outcome`) |
| **detection-as-code** | detections written as versioned, tested rules over the log stream |
| **UEBA** | User & Entity Behaviour Analytics — baseline normal, score deviations |
| **T1070** | MITRE ATT&CK technique: Indicator Removal (clearing logs) |
| **the 5 W's** | WHO / WHAT / WHEN / WHERE + OUTCOME — the fields a good audit event needs |

# Reference

## 1. Setup (container)

```bash
bash start-lab.sh
bash /lab/setup.sh                 # rsyslog, python3, jq
cp -r /lab/demo ~/demo && cd ~/demo
```

## 2. Read the three log formats (samples/)

```bash
# text (syslog): brute-force IP + sudo users
grep "Failed password" samples/auth.log | grep -oE 'from [0-9.]+' | sort | uniq -c   # 6 from 203.0.113.9
grep " sudo:" samples/auth.log | grep -oE 'sudo: +[a-z]+' | awk '{print $2}' | sort -u
# structured (journald): warnings+ as fields
jq -r 'select((.PRIORITY|tonumber) <= 4) | [._HOSTNAME, .SYSLOG_IDENTIFIER, .MESSAGE] | @tsv' samples/journald.json
# kernel (auditd): watched-file writes by key, failed auth
grep -oE 'key="[a-z-]+"' samples/auditd.log | sort | uniq -c
grep -c 'res=failed' samples/auditd.log
```

## 3. Live local logging + forwarding

```bash
rsyslogd 2>/dev/null                         # start local syslog (CONTAINER only; a real host already runs it)
logger -p auth.info "test line"; tail -n1 /var/log/auth.log   # auth.* -> auth.log  (plain logger "x" -> /var/log/syslog)
python3 ~/demo/syslog_collector.py &         # collector on 127.0.0.1:5514
logger -n 127.0.0.1 -P 5514 -d --rfc5424 "user=alice action=login outcome=success"
cat ~/collected.log                          # the forwarded line, on the "collector"
```

## 4. Structured audit events + detection

```bash
python3 ~/demo/audit_log.py                  # writes ~/audit.jsonl (12 events)
python3 ~/demo/log_analyze.py                # -> BRUTE-FORCE, PRIV-CHANGE x2, OFF-HOURS
```

## 5. REAL host — journald + auditd (Part E, run on your Ubuntu, with sudo)

```bash
# journald
journalctl -u ssh.service --since "today"
journalctl -p err -b
journalctl -o json --since "10 min ago" | jq -r '.MESSAGE'
sudo mkdir -p /var/log/journal && sudo systemctl restart systemd-journald   # make persistent
sudo journalctl --vacuum-time=30d
# auditd
sudo apt-get install -y auditd
sudo auditctl -w /etc/passwd -p wa -k identity
sudo auditctl -a always,exit -F arch=b64 -S execve -F euid=0 -k root-cmd
sudo useradd auditest; sudo ausearch -k identity -i | tail -20; sudo aureport -au; sudo userdel auditest
```

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| `logger -p auth.info` line not in /var/log/syslog | auth events route to **/var/log/auth.log**, not syslog | `tail /var/log/auth.log` (or use plain `logger "x"` -> syslog) |
| `rsyslogd: pidfile ... already exist` on a real host | rsyslog already runs as a service | don't start it; just `logger` + `tail`; check `systemctl status rsyslog` |
| `imklog: cannot open /proc/kmsg` in a container | kernel-log reader can't run unprivileged | harmless — user messages still log; run `rsyslogd 2>/dev/null` |
| collector prints nothing | not started, or wrong port | `python3 syslog_collector.py &`; send to `-P 5514` |
| `journalctl` empty in the container | no systemd/journald in a plain container | that's expected — journald is Part E (real host) |
| `auditctl: audit support not in kernel` | WSL2 kernel lacks audit | use your Week-1 Ubuntu **VM**, not WSL, for auditd |
| audit rules gone after reboot | set at runtime only | put them in `/etc/audit/rules.d/*.rules`; `-e 2` makes them immutable |

## 7. Tie-in + where this goes

- **NETCONF/NMS:** forward sshd/sudo, `auditd` watches on `/etc/netconf` + identity files, and the **NACM permit/deny stream** (Week 8) to **Elastic**; normalize to ECS; retain + time-sync.
- **Next week (attacker methodology & recon):** passive recon, OSINT, the cyber kill chain and MITRE ATT&CK — the attacker's side of the events you just learned to record.
- **Detection (Level 3):** detection-as-code, UEBA baselining, and an LLM-assisted SOC — all built on the clean, forwarded, structured logs from this week.
