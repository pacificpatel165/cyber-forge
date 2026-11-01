# Week 11 · Level 1 capstone — Practice & validation

> The capstone *is* the practice. This file is your **validation checklist** — prove each domain is actually hardened, not just configured — plus **stretch goals** for going further. Work on your VM, with a snapshot taken.

## Validation checklist — prove it, don't assume it

For each domain, run the **test** and confirm the **expected** result. "Configured" isn't "working" until you've checked.

| # | Domain | Test | Expected |
|---|---|---|---|
| 1 | Accounts | `sudo awk -F: '($2==""){print}' /etc/shadow` | (no output — no empty passwords) |
| 2 | SSH | `sudo sshd -T \| grep -E 'permitrootlogin\|passwordauth'` | `permitrootlogin no`, `passwordauthentication no` |
| 3 | Firewall | `sudo ufw status verbose` | `Status: active`, default deny incoming, only needed ports allowed |
| 4 | Patching | `systemctl is-enabled unattended-upgrades` | `enabled` |
| 5 | Surface | `sudo ss -tlnp` | few/no non-loopback listeners beyond what you intend |
| 6 | Audit | `sudo auditctl -l` then `sudo useradd t; sudo ausearch -k identity -i \| tail; sudo userdel t` | the `/etc/passwd` write appears |
| 7 | Kernel | `sysctl net.ipv4.conf.all.rp_filter kernel.randomize_va_space` | `= 1`, `= 2` |
| 8 | Filesystem | `sudo find /etc -xdev -type f -perm -0002` | (no output) |
| 9 | sudo | `sudo grep -rn NOPASSWD /etc/sudoers /etc/sudoers.d` | (no output, or a justified exception) |
| 10 | Time | `timedatectl show -p NTPSynchronized --value` | `yes` |

> **Done when:** `sudo bash harden_audit.sh` shows all ten domains **PASS** (or a WARN you've documented), and the score is **90%+**.

## Prove it the attacker's way — before/after scan (Week 10)

From a **second box you own** (or the VM's own `127.0.0.1`), scan before and after hardening:

```bash
nmap -sV <vm-ip>        # before: note open ports + versions
# ... harden ...
nmap -sV <vm-ip>        # after: fewer ports, firewall drops, less version leakage
```

Save both to `evidence/nmap-before-after.txt`. **Why:** the external view is the most honest proof your attack surface shrank — it's what a real attacker would see.

## Prove the detection works (Week 9)

```bash
# from another box, make a few failed SSH attempts to the VM, then on the VM:
sudo journalctl -u ssh --since "5 min ago" | grep -i 'failed\|invalid'
# and the auditd identity watch:
sudo ausearch -k identity -i | tail
```

**Why:** hardening *prevents*; logging *catches what slips through*. Showing both — the control **and** the detection — is what makes section 5 of your write-up real.

## Stretch goals (optional — level up the repo)

- **fail2ban** — auto-ban IPs after repeated failed logins (`sudo apt install fail2ban`). Turns the Week-9 brute-force *detection* into *response*.
- **Lynis** — run the real auditor (`sudo apt install lynis; sudo lynis audit system`) and compare its findings and hardening index with your `harden_audit.sh`.
- **AppArmor** — confirm it's enforcing (`sudo aa-status`); add a profile for a service (mandatory access control, Week 8's MAC in practice).
- **Ansible** — turn your runbook into an **idempotent playbook** so the whole baseline re-applies with one command. This is the leap from "I hardened a host" to "I can harden a fleet" — the single most impressive thing in the repo.
- **CIS Benchmark** — map five of your controls to their CIS item numbers in `docs/`, to show you can speak the standard.

<details><summary>Show what "excellent" looks like</summary>

- Every validation-checklist test passes, verified (not assumed).
- `evidence/` holds **audit-before.txt**, **audit-after.txt**, and **nmap-before-after.txt** — real artifacts, not screenshots of claims.
- The README fills all eight beats (Problem → … → Write-up) and **justifies** any remaining WARN.
- At least one stretch goal done — ideally the **Ansible playbook**, because repeatability is what separates a hobbyist from an engineer.
- You can explain, for any single line in the runbook, *what it does, what it defends against, and which week it came from.*

</details>

**Rules of engagement:** harden only a host you own, snapshot first, and scan only your own VM/IP. The firewall and SSH changes can lock you out — keep a console open.
