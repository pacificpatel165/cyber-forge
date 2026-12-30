# Week 11 · Level 1 capstone — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I hardened (host + role)


### Before / after audit score
- before: __%   top FAILs:
- after:  __%   remaining WARNs (and why accepted):


### The one change I'm most glad I made (and why)


### What nearly locked me out / gotcha


### My linux-hardening-lab repo URL


### Follow-ups / questions for Level 2 (network scanning & enumeration)


---

# Glossary — abbreviations & keywords

| Term | Meaning |
|---|---|
| **Hardening** | reducing a system's attack surface + weaknesses to a defensible baseline |
| **Defense in depth** | layered controls — a failure at one layer is caught by the next |
| **Baseline** | the agreed secure configuration a host must meet |
| **CIS Benchmark** | the industry-standard consensus hardening checklist per OS |
| **CIS-CAT / Lynis** | tools that score a host against hardening guidance |
| **DISA STIG** | the US DoD hardening standard (stricter than CIS) |
| **Attack surface** | every point where the host can be reached/attacked (Week 10) |
| **Least privilege** | grant the minimum access needed (Week 8) |
| **SUID / SGID** | binaries running as owner/group — audit + minimize (Week 3) |
| **PAM / pwquality** | Linux auth framework / password-strength policy module |
| **sysctl** | runtime kernel parameters (rp_filter, ASLR, ip_forward) |
| **UFW / nftables** | the host firewall enforcing default-deny |
| **auditd / -e 2** | kernel audit trail (Week 9) / make its rules immutable until reboot |
| **unattended-upgrades** | automatic security patching |
| **fail2ban** | auto-ban IPs after repeated failed logins (detection -> response) |
| **AppArmor / SELinux** | Mandatory Access Control — confine a program to a profile |
| **config-as-code / Ansible** | express the baseline as idempotent code, applied fleet-wide |
| **idempotent** | safe to re-run; ensures a desired state each time |
| **config drift** | a host silently falling below its baseline over time |
| **golden image** | a hardened template hosts are rebuilt from (immutable infra) |

# Reference

## 1. Audit (read-only — run before & after)

```bash
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-11-level1-capstone
sudo bash demo/harden_audit.sh | tee audit-before.txt    # BEFORE (run locally on WSL — no scp/ssh)
# ... apply the runbook ...
sudo bash demo/harden_audit.sh | tee audit-after.txt     # AFTER — score should jump
# WSL2: auditd domain prints SKIP (no kernel audit) and is left OUT of the score.
# Force-skip on any host:  sudo SKIP_AUDITD=1 bash demo/harden_audit.sh   # variable AFTER sudo, see warning below
```

> [!WARNING]
> Write `sudo SKIP_AUDITD=1 bash …`, not `SKIP_AUDITD=1 sudo bash …`. `sudo` resets the environment, so a variable set before it never reaches the script.

## 2. The ten domains — fix + verify (cheat-sheet)

```bash
# 1 accounts   : sudo awk -F: '($2=="")' /etc/shadow ; sudo chmod 640 /etc/shadow
# 2 ssh        : PermitRootLogin no + PasswordAuthentication no ; sudo sshd -T | grep permitroot
# 3 firewall   : sudo ufw default deny incoming; sudo ufw allow 22/tcp; sudo ufw enable   (<- allow SSH FIRST)
# 4 patching   : sudo apt install unattended-upgrades
# 5 surface    : sudo ss -tlnp ; bind to 127.0.0.1 / disable unneeded services
# 6 audit      : N/A on WSL (auditor SKIPs it). Real VM: sudo apt install auditd; watches in /etc/audit/rules.d/*.rules + '-e 2'
# 7 kernel     : /etc/sysctl.d/99-hardening.conf (rp_filter=1, randomize_va_space=2, ip_forward=0); sysctl --system
# 8 filesystem : sudo find /etc -xdev -type f -perm -0002 ; review SUID: find / -perm -4000
# 9 sudo       : sudo grep -rn NOPASSWD /etc/sudoers* ; remove via visudo
# 10 time      : sudo timedatectl set-timezone UTC; enable systemd-timesyncd
```

## 3. Safety (undo + don't lock yourself out)

```bash
# BACK UP first (PowerShell on Windows) — make the folder FIRST, export won't create it:
#   wsl -l -v ; mkdir C:\WSL-Backups ; wsl --shutdown ; wsl --export Ubuntu C:\WSL-Backups\wk11-before.tar   # 'Ubuntu' = your exact NAME from wsl -l -v (case-sensitive)
#   roll back:  wsl --import Ubuntu-Restore C:\WSL-Backups\Ubuntu-Restore C:\WSL-Backups\wk11-before.tar   (separate VirtualBox VM? take a hypervisor Snapshot)
# Lock-out warnings below are REMOTE-SSH ONLY — on WSL you use the local terminal, so you can't cut yourself off:
# Firewall: ALWAYS 'ufw allow 22/tcp' BEFORE 'ufw enable'.
# SSH: test key login (ssh -i key you@host, no password) BEFORE 'PasswordAuthentication no'.
```

## 4. Validate the attacker's way (from a box you own)

```bash
nmap -sV <vm-ip>                         # before vs after — fewer ports, less version leak
# detection works?  journalctl -u ssh | grep -i failed  ;  sudo ausearch -k identity -i
```

## 5. The repo (the deliverable)

```
linux-hardening-lab/
  README.md            # Problem -> Architecture -> Attack -> Evidence -> Detection -> Fix -> Tests -> Write-up
  docs/{threat-model,hardening-runbook}.md
  scripts/harden_audit.sh
  evidence/{audit-before,audit-after,nmap-before-after}.txt
```

## 6. Gotchas

| Symptom | Cause | Fix |
|---|---|---|
| locked out after `ufw enable` (remote SSH) | didn't allow SSH first | local console/WSL terminal: `sudo ufw allow 22/tcp` — can't happen on WSL |
| locked out after SSH hardening (remote SSH) | key not working before disabling passwords | local console/WSL terminal: re-enable password auth, fix key, retry |
| auditd domain shows **SKIP** on WSL | WSL2 kernel has no CONFIG_AUDIT | expected — it's excluded from the score; run it on a Multipass/VirtualBox VM if you want it live (Appendix) |
| audit score lower than expected | FAILs still open, or run in the disposable container | harden the 9 WSL domains; the `start-lab.sh` container is preview-only — use your WSL distro |
| audit rules gone after reboot (on a VM) | set at runtime only | put them in `/etc/audit/rules.d/*.rules`; `-e 2` for immutable |
| time domain WARN on WSL | WSL syncs its clock from Windows, timesyncd may not run | expected on WSL — set UTC tz and document it; not a real miss |
| `ss`/`ufw` "command not found" | package missing | `sudo apt install iproute2 ufw` |

## 7. Tie-in + where this goes

- **NMS:** every management/collector host needs this baseline; at fleet scale -> Ansible-enforced baseline + Lynis/CIS scores shipped to Elastic for continuous compliance.
- **Next (Level 2 — network scanning & enumeration):** Nmap deep dive, traffic analysis, web & API security — you'll *attack* lab targets you own to learn the defences.
- **Level 1 is DONE** once linux-hardening-lab is pushed with before/after evidence. That repo is the portfolio proof.
