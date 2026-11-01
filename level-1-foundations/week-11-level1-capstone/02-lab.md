# Week 11 · Level 1 capstone — the hardening runbook

> Harden one **real Ubuntu VM** end to end, auditing before and after. Work through the domains in order; each step says the **command**, the **verify**, and the **week** it comes from. At the end you'll have a measured before/after and the material for your `linux-hardening-lab` repo.

![Ten weeks become controls on this one host](img/capstone-map.svg)

---

## Contents

- [How to read this lab](#how-to-read-this-lab)
- [Step 0 — snapshot and baseline audit](#step-0--snapshot-and-baseline-audit)
- [Part A — Identity & access (Tue)](#part-a--identity--access-tue)
- [Part B — Attack surface: firewall, services, patching (Wed)](#part-b--attack-surface-firewall-services-patching-wed)
- [Part C — Host internals: kernel, filesystem, time (Thu)](#part-c--host-internals-kernel-filesystem-time-thu)
- [Part D — Logging, audit & the write-up (Fri)](#part-d--logging-audit--the-write-up-fri)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab

**Where it runs:** your **real, persistent Ubuntu VM** (the one from Week 1), as a user with `sudo`. Not the disposable container — hardening must survive a reboot.

**Two safety rules — read them:**
1. **Snapshot the VM first** (Step 0). If a change locks you out, you roll back, not rebuild.
2. **Two steps can lock you out of SSH** — enabling the firewall without allowing SSH, and turning off password auth without working keys. Each has a bold warning. Keep a **second console open** (the VM's local console in VirtualBox/VMware) while you do them.

Each step maps to one domain in `harden_audit.sh`, so you can watch your score climb.

---

## Step 0 — snapshot and baseline audit

```bash
# 1. SNAPSHOT the VM now (in VirtualBox/VMware: Take Snapshot). This is your undo.
# 2. copy the auditor onto the VM and run the BEFORE audit:
scp demo/harden_audit.sh you@your-vm:~/            # from your repo; or git clone on the VM
ssh you@your-vm
sudo bash harden_audit.sh | tee audit-before.txt   # read-only; saves the before score
```

**What you should see:** a scorecard across ten domains with PASS/WARN/FAIL and an overall **score** — likely 40–70% on a stock install. Keep `audit-before.txt`; it's **evidence section 4** of your write-up. Now drive every FAIL to PASS.

---

## Part A — Identity & access (Tue)

*Domains 1, 2, 9 — Weeks 3, 6, 8.*

### A1 · accounts & passwords (Weeks 3, 6)

```bash
# no accounts with empty passwords; lock any service account that shouldn't log in
sudo awk -F: '($2==""){print $1" has EMPTY password"}' /etc/shadow
# confirm only root is UID 0
awk -F: '($3==0){print $1}' /etc/passwd            # should print only: root
# strong password policy (PAM): install pwquality and require length/complexity
sudo apt-get install -y libpam-pwquality
# in /etc/security/pwquality.conf set e.g.:  minlen = 14   (and dcredit/ucredit/ocredit as policy)
# correct perms on the password files
sudo chmod 640 /etc/shadow && sudo chmod 644 /etc/passwd
```

**Verify:** the audit's domain 1 flips to **PASS**. **Why:** least privilege starts with the account model — no empty passwords, one root, a policy that stops weak passwords at the source (Week 6's lesson, enforced by PAM).

### A2 · SSH — keys, no root login

> **⚠ Lock-out risk:** before disabling password auth, make sure your **SSH key works**. Test `ssh -i <key> you@vm` in a *new* terminal and confirm it logs in **without** a password. Keep a local console open.

```bash
# 1. ensure your public key is installed (from your workstation):
ssh-copy-id you@your-vm            # if not already done
# 2. harden the daemon — edit /etc/ssh/sshd_config.d/99-hardening.conf:
sudo tee /etc/ssh/sshd_config.d/99-hardening.conf >/dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
EOF
sudo systemctl restart ssh
```

**Verify:** `sudo sshd -T | grep -E 'permitrootlogin|passwordauthentication'` shows `no`/`no`; audit domain 2 → **PASS**. **Why:** SSH is the main remote door — keys-only defeats password guessing (the Week-6 brute-force threat), and no-root-login forces named, auditable logins.

### A3 · sudo least privilege (Week 8)

```bash
# find any NOPASSWD rule (a standing privilege-escalation convenience)
sudo grep -rn 'NOPASSWD' /etc/sudoers /etc/sudoers.d 2>/dev/null
# remove/narrow it so sudo always re-authenticates. Edit safely with:
sudo visudo -f /etc/sudoers.d/<file>
```

**Verify:** audit domain 9 → **PASS**. **Why:** Week 8's deny-by-default, on the host — a stolen session shouldn't hand over passwordless root.

---

## Part B — Attack surface: firewall, services, patching (Wed)

*Domains 3, 4, 5 — Week 10 + patching.*

### B1 · the host firewall — default deny

> **⚠ Lock-out risk:** `ufw enable` starts blocking immediately. **Allow SSH first**, or you'll cut your own connection.

```bash
sudo apt-get install -y ufw
sudo ufw default deny incoming          # deny everything inbound by default
sudo ufw default allow outgoing
sudo ufw allow 22/tcp                    # <-- ALLOW SSH BEFORE ENABLING
# allow only the other services this host must serve, e.g.:  sudo ufw allow 443/tcp
sudo ufw enable
sudo ufw status verbose
```

**Verify:** audit domain 3 → **PASS**. **Why:** default-deny is the perimeter layer — only the ports you explicitly need are reachable (Week 10's "shrink the surface", enforced).

### B2 · close / bind unneeded services (Week 10)

```bash
# what's listening, and on which interface?
sudo ss -tlnp
# for each service NOT meant to be public: bind it to 127.0.0.1 (in its config) or disable it:
sudo systemctl disable --now <service>   # e.g. a database you don't need network-exposed
```

**Verify:** `ss -tlnp` shows few non-loopback listeners; audit domain 5 → **PASS**. **Why:** every reachable service is attack surface; bind internal ones to loopback, firewall or VPN the rest (compare the `nmap` outside-view from Week 10 with this inside-view).

### B3 · automatic security patching

```bash
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades    # enable it
```

**Verify:** audit domain 4 → **PASS**. **Why:** an unpatched known-CVE version is the easiest exploit (Week 10's fingerprint → CVE chain); automatic security updates close that window without manual effort.

---

## Part C — Host internals: kernel, filesystem, time (Thu)

*Domains 7, 8, 10 — Week 3 + sysctl.*

### C1 · kernel hardening (sysctl)

```bash
sudo tee /etc/sysctl.d/99-hardening.conf >/dev/null <<'EOF'
net.ipv4.conf.all.rp_filter = 1          # reverse-path filter (anti-spoofing)
net.ipv4.ip_forward = 0                  # not a router
kernel.randomize_va_space = 2            # full ASLR
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.tcp_syncookies = 1              # SYN-flood resistance
EOF
sudo sysctl --system
```

**Verify:** audit domain 7 → **PASS**. **Why:** kernel-level network and memory protections — cheap, high-value defaults that blunt spoofing, routing abuse, and memory-corruption exploits.

### C2 · filesystem — world-writable & SUID (Week 3)

```bash
# find and fix world-writable files outside tmp
sudo find / -xdev -type f -perm -0002 ! -path '/proc/*' 2>/dev/null
# review SUID/SGID binaries — know every one; remove the bit from any you don't need
sudo find / -xdev -type f \( -perm -4000 -o -perm -2000 \) 2>/dev/null
```

**Verify:** audit domain 8 → **PASS** (no world-writable under `/etc`), SUID list reviewed. **Why:** a world-writable system file or an unnecessary SUID binary is a privilege-escalation path (Week 3) — the auditor flags them; you justify or remove each.

### C3 · time sync (Week 9)

```bash
sudo timedatectl set-timezone UTC          # log in UTC
sudo systemctl enable --now systemd-timesyncd
timedatectl show -p NTPSynchronized --value # -> yes
```

**Verify:** audit domain 10 → **PASS**. **Why:** without synced UTC time, logs from this host can't be correlated with others — the foundation of the next part.

---

## Part D — Logging, audit & the write-up (Fri)

*Domain 6 — Week 9 — then re-audit and build the repo.*

### D1 · logging & the audit trail (Week 9)

```bash
# rsyslog running, and forwarding off-host (point @@ at your collector; TLS port 6514):
sudo systemctl enable --now rsyslog
# echo '*.*  @@your-collector:6514' | sudo tee /etc/rsyslog.d/90-forward.conf   # when you have one
# auditd with watches on the identity + config files (from Week 9):
sudo apt-get install -y auditd
sudo tee /etc/audit/rules.d/hardening.rules >/dev/null <<'EOF'
-w /etc/passwd -p wa -k identity
-w /etc/shadow -p wa -k identity
-w /etc/sudoers -p wa -k priv
-w /etc/ssh/sshd_config -p wa -k sshd
-e 2
EOF
sudo augenrules --load && sudo systemctl enable --now auditd
sudo auditctl -l                              # rules loaded
```

**Verify:** audit domain 6 → **PASS**; test it — `sudo useradd probe; sudo ausearch -k identity -i | tail` shows the write; `sudo userdel probe`. **Why:** this is the evidence layer — auditd records who touched identity/config files, and forwarding (Week 9) puts logs where an attacker on this host can't erase them.

### D2 · the "after" audit — prove it

```bash
sudo bash harden_audit.sh | tee audit-after.txt
```

**What you should see:** nearly all **PASS**, the score up to **90%+**, FAILs gone. Any remaining WARN should be a **conscious, documented** decision (e.g. a service that must listen publicly). Keep `audit-after.txt` — the before/after pair is your proof.

### D3 · build the portfolio repo

```bash
# structure it like the diagram; the template is your README starting point:
mkdir -p linux-hardening-lab/{docs,scripts,evidence}
cp demo/harden_audit.sh linux-hardening-lab/scripts/
cp audit-before.txt audit-after.txt linux-hardening-lab/evidence/
cp demo/WRITEUP-TEMPLATE.md linux-hardening-lab/README.md    # then fill all 8 sections
# add: docs/threat-model.md (Week 2), docs/hardening-runbook.md (what you did)
# and a before/after nmap in evidence/ (Week 10)
cd linux-hardening-lab && git init && git add -A && git commit -m "Level 1 capstone: hardened + audited host"
```

**Why:** the README's eight beats — **Problem → Architecture → Attack → Evidence → Detection → Fix → Tests → Write-up** — turn your work into the story that gets you hired. The before/after scorecards are what make it credible: not a claim, a measurement.

---

## What "good" looks like this week

- You **snapshotted**, ran a **before** audit, hardened **all ten domains**, and ran an **after** audit with a visibly higher score — FAILs eliminated.
- You can explain **every change** and which week it came from, and justify any remaining WARN.
- You didn't lock yourself out (SSH keys tested, firewall allowed SSH first).
- You tested a control, not just set it — an `auditd` watch caught a write to `/etc/passwd`.
- You pushed **`linux-hardening-lab`** with the runbook, the audit script, before/after **evidence**, and a README that tells the Problem → Proof story.
- **Level 1 is done.**
