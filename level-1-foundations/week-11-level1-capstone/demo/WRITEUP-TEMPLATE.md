# linux-hardening-lab — <your host name>

> Level 1 capstone · a Linux host hardened end-to-end and audited, with before/after evidence.
> Copy this file to your `linux-hardening-lab` repo as `README.md` and fill every section.

## 1. Problem
A fresh Ubuntu install is insecure by default — open to remote login, no firewall, no audit trail.
This project hardens one host across ten domains and proves the improvement.

## 2. Architecture
- Host: <Ubuntu 22.04 VM, role, what it runs>
- Trust boundaries (Week 2): <who/what can reach it, from where>
- What I'm protecting: <data / service on this host>

## 3. Attack / failure — the "before" state
What an attacker sees first (Week 10):

```
# paste: nmap -sV <host>   (from another box you own, or localhost)
```

Open ports / exposed services / leaked versions: <list>

## 4. Evidence — the "before" audit
```
# paste the output of:  sudo bash scripts/harden_audit.sh
# (save it to evidence/audit-before.txt)
```
Score before: __%  ·  FAILs: <list the open doors>

## 5. Detection — how I'd catch an attack
If this host were attacked, these show up in the logs (Week 9):
- port scan -> connection burst across ports
- login probing -> repeated Failed password (auth.log)
- privilege change -> auditd watch on /etc/passwd, /etc/sudoers

## 6. Fix — the hardening applied
Per domain (Week in brackets), what I changed and why:
- Accounts & auth (W3,6): <...>
- SSH: PermitRootLogin no, keys only
- Firewall (W10): ufw default deny, allow <only needed>
- Patching: unattended-upgrades enabled
- Attack surface (W10): <ports closed / bound to localhost>
- Logging & audit (W9): rsyslog forwarding + auditd watches on <files>
- Kernel (sysctl): rp_filter=1, randomize_va_space=2, ip_forward=0
- Filesystem (W3): fixed world-writable, reviewed SUID
- Privilege/sudo (W8): removed NOPASSWD, least privilege
- Time (W9): NTP synced, UTC

## 7. Tests — the "after" proof
```
# paste: sudo bash scripts/harden_audit.sh   (save to evidence/audit-after.txt)
# paste: nmap -sV <host>  again
```
Score after: __%  ·  remaining WARNs and why they're accepted: <...>

## 8. Write-up — what I learned & next steps
- Biggest surprise: <...>
- What I'd automate next: <e.g. Ansible playbook, CIS benchmark via Lynis>
- How this maps to the NMS management plane: <...>
