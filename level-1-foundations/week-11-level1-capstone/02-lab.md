# Week 11 · Level 1 capstone — the hardening runbook

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** An Ubuntu host you may change. **Take a snapshot or WSL export first.**
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> Harden one Ubuntu host end to end, auditing before and after. **Your WSL2 Ubuntu (the Week-1 setup) is the host** — 9 of the 10 domains run live there; only the `auditd` domain is N/A on WSL2 and is auto-skipped by the auditor (optional appendix shows how to run it on a throwaway VM). Work through the domains in order; each step gives the **command**, the **verify**, and the **week** it comes from. At the end you'll have a measured before/after and the material for your `linux-hardening-lab` repo.

![Ten weeks become controls on this one host](img/capstone-map.svg)

---

## Contents

- [How to read this lab](#how-to-read-this-lab)
- [Step 0 — back up and baseline audit](#step-0--back-up-and-baseline-audit)
- [Part A — Identity & access (Tue)](#part-a--identity--access-tue)
- [Part B — Attack surface: firewall, services, patching (Wed)](#part-b--attack-surface-firewall-services-patching-wed)
- [Part C — Host internals: kernel, filesystem, time (Thu)](#part-c--host-internals-kernel-filesystem-time-thu)
- [Part D — Logging, audit & the write-up (Fri)](#part-d--logging-audit--the-write-up-fri)
- [Appendix — run the auditd domain on a VM (optional)](#appendix--run-the-auditd-domain-on-a-vm-optional)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## How to read this lab

**Where it runs:** your **WSL2 Ubuntu** — the same box you've used all along — as a user with `sudo`. Hardening must survive a reboot, so this is your persistent distro, not the disposable `start-lab.sh` container.

**What runs where, honestly:** 9 of the 10 audit domains (accounts, SSH, firewall, patching, surface, kernel sysctl, filesystem, sudo, time) run live in WSL2. The 10th — **`auditd`** (domain 6) — cannot: the WSL2 kernel ships without `CONFIG_AUDIT`, exactly as you hit in Week 9. The auditor **auto-detects WSL and SKIPs that domain**, leaving it out of the score, so your percentage reflects only what you can actually control. If you want to exercise auditd for real once, the [Appendix](#appendix--run-the-auditd-domain-on-a-vm-optional) spins up a throwaway VM in one command — it's optional, not required for the capstone.

**Two safety notes — read them:**
1. **Back up the distro first** (Step 0): `wsl --export`. If a change wedges something, you re-import instead of rebuilding. (If you're hardening a *separate* VirtualBox/VMware VM instead, take a hypervisor **Snapshot** there — see Step 0.)
2. **Two steps can lock out *remote* SSH** — enabling the firewall without allowing SSH, and turning off password auth without working keys. Each has a bold warning. **On WSL these are low-risk**, because you reach the box through the WSL terminal directly, not over SSH — so you can't cut your own connection. The warnings matter only if you also log into this host over SSH from another machine.

Each step maps to one domain in `harden_audit.sh`, so you can watch your score climb.

---

## Step 0 — back up and baseline audit

```bash
# 1. BACK UP the WSL distro first (run in PowerShell on Windows). This is your undo.
#    wsl -l -v                                  # confirm the exact distro NAME — yours is likely just 'Ubuntu'
#    mkdir C:\WSL-Backups                        # make the target folder FIRST — wsl --export won't create it
#    wsl --shutdown
#    wsl --export Ubuntu C:\WSL-Backups\wk11-before.tar      # <- use YOUR exact name from wsl -l -v (case-sensitive)
#    # roll back later (imports a NEW distro, non-destructive):
#    #   wsl --import Ubuntu-Restore C:\WSL-Backups\Ubuntu-Restore C:\WSL-Backups\wk11-before.tar

# 2. run the BEFORE audit — locally, right where the repo already is (no scp/ssh needed):
cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-11-level1-capstone
sudo bash demo/harden_audit.sh | tee audit-before.txt   # read-only; saves the before score
```

**What you should see:** a scorecard across the ten domains with PASS/WARN/FAIL (and a cyan **SKIP** on auditd, since you're on WSL2) plus an overall **score** — likely 40–70% on a stock install. The auditd SKIP is excluded from the denominator, so it doesn't drag the number. Keep `audit-before.txt`; it's **evidence section 4** of your write-up. Now drive every FAIL to PASS.

> **Hardening a separate VM instead?** If your target is a real VirtualBox/VMware Ubuntu VM (not WSL), take a hypervisor **Snapshot** first (`VBoxManage snapshot "<vm>" take wk11-before`, or VMware's *Take Snapshot*), then either `git clone` the repo on that VM, or copy just the script over: `scp demo/harden_audit.sh you@your-vm:~/` then `ssh you@your-vm` and run it there. On a real VM the auditd domain runs live — no SKIP.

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

> **⚠ Lock-out risk (remote SSH only):** before disabling password auth, make sure your **SSH key works** — test `ssh -i <key> you@vm` from another machine and confirm it logs in **without** a password. **On WSL this is low-risk**: you use the local terminal, so a broken SSH config can't lock you out. Still harden the daemon — many WSL users also expose SSH — just don't panic about lockout here.

```bash
# 1. ensure your public key is installed (from the machine you'll SSH *from*):
ssh-copy-id you@your-host            # if not already done
# 2. harden the daemon — edit /etc/ssh/sshd_config.d/99-hardening.conf:
sudo tee /etc/ssh/sshd_config.d/99-hardening.conf >/dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
EOF
sudo systemctl restart ssh 2>/dev/null || sudo service ssh restart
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

> **⚠ Lock-out risk (remote SSH only):** `ufw enable` starts blocking immediately. If you reach this host **over SSH from another machine**, **allow SSH first** or you'll cut that connection. **On WSL it's safe** — your terminal isn't an SSH session — but allow 22 anyway so the rule set is correct. (Note: WSL2 has a real kernel with netfilter, so `ufw` works here.)

```bash
sudo apt-get install -y ufw
sudo ufw default deny incoming          # deny everything inbound by default
sudo ufw default allow outgoing
sudo ufw allow 22/tcp                    # <-- ALLOW SSH BEFORE ENABLING (habit: always)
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

**Verify:** `ss -tlnp` shows few non-loopback listeners; audit domain 5 → **PASS**. **Why:** every reachable service is attack surface; bind internal ones to loopback, firewall or VPN the rest (compare the `nmap` outside-view from Week 10 with this inside-view — and recall `python3 -m http.server` binds `0.0.0.0` by default, exactly the kind of off-loopback listener this domain flags).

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

**Verify:** audit domain 7 → **PASS**. **Why:** kernel-level network and memory protections — cheap, high-value defaults that blunt spoofing, routing abuse, and memory-corruption exploits. *(WSL note: these sysctls apply to your WSL2 kernel and read back fine; a couple may already be set by the distro.)*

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
sudo systemctl enable --now systemd-timesyncd 2>/dev/null
timedatectl show -p NTPSynchronized --value # -> yes  (on a normal host)
```

**Verify:** audit domain 10 → **PASS** (or WARN on WSL). **Why:** without synced UTC time, logs from this host can't be correlated with others — the foundation of the next part. *(WSL note: WSL2 syncs its clock from the Windows host, so `systemd-timesyncd` may not run and this domain can read as WARN — that's expected on WSL; set the UTC timezone and move on, it's a documented platform quirk, not a miss.)*

---

## Part D — Logging, audit & the write-up (Fri)

*Domain 6 — Week 9 — then re-audit and build the repo.*

### D1 · logging & the audit trail (Week 9)

```bash
# rsyslog running, and forwarding off-host (point @@ at your collector; TLS port 6514):
sudo systemctl enable --now rsyslog 2>/dev/null || sudo service rsyslog start
# echo '*.*  @@your-collector:6514' | sudo tee /etc/rsyslog.d/90-forward.conf   # when you have one
```

**Verify:** the auditor's rsyslog check (domain 6) → **PASS**. **Why:** this is the evidence layer — logs record who did what, and forwarding (Week 9) puts them where an attacker on this host can't erase them.

> **auditd — optional on WSL (domain 6, kernel-audit half).** The WSL2 kernel has no `CONFIG_AUDIT`, so `auditd` cannot load rules here — the auditor **SKIPs** it and leaves it out of your score. That's a legitimate, documentable outcome: *"control N/A on this platform."* You've two honest ways to close the gap in your write-up:
> - **Document it as platform-N/A** (recommended for the capstone): note WSL2 lacks kernel audit, cite the Week-9 samples you already analysed, and move on. 9 domains live is a complete Level-1 result.
> - **Run it live once on a throwaway VM** — see the [Appendix](#appendix--run-the-auditd-domain-on-a-vm-optional). Then paste that VM's `ausearch` output into your evidence folder.

### D2 · the "after" audit — prove it

```bash
sudo bash demo/harden_audit.sh | tee audit-after.txt
```

**What you should see:** nearly all **PASS**, the score up to **90%+** of the scored domains, FAILs gone. The auditd line stays **SKIP** on WSL (not a failure — excluded from the score). Any remaining WARN should be a **conscious, documented** decision (e.g. a service that must listen publicly, or the WSL time-sync quirk). Keep `audit-after.txt` — the before/after pair is your proof.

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

**Why:** the README's eight beats — **Problem → Architecture → Attack → Evidence → Detection → Fix → Tests → Write-up** — turn your work into the story that gets you hired. The before/after scorecards are what make it credible: not a claim, a measurement. In the write-up, name the WSL auditd SKIP explicitly and say how you'd cover it in production (auditd on the real host, forwarded to Elastic) — showing you know *why* a control is N/A is itself a senior signal.

---

## Appendix — run the auditd domain on a VM (optional)

You don't need this for the capstone, but if you want domain 6 to run **live** once, stand up a throwaway systemd Ubuntu with a real audit-capable kernel. **Multipass** is the lightest way (no VirtualBox GUI):

```bash
# on Windows/macOS host — install Multipass once, then:
multipass launch 22.04 --name sec --cpus 2 --memory 2G --disk 10G
multipass shell sec
# --- now inside the VM (has CONFIG_AUDIT) ---
sudo apt-get update && sudo apt-get install -y auditd
sudo tee /etc/audit/rules.d/hardening.rules >/dev/null <<'EOF'
-w /etc/passwd -p wa -k identity
-w /etc/shadow -p wa -k identity
-w /etc/sudoers -p wa -k priv
-w /etc/ssh/sshd_config -p wa -k sshd
-e 2
EOF
sudo augenrules --load && sudo systemctl enable --now auditd
sudo auditctl -l                              # rules loaded
# prove it works, then capture the evidence:
sudo useradd probe; sudo ausearch -k identity -i | tail; sudo userdel probe
# clean up when done:  multipass delete sec && multipass purge
```

A plain **VirtualBox/VMware** Ubuntu VM works identically — install `auditd` and run the same block. Paste the `ausearch` output into `evidence/` and your capstone covers all ten domains live. *(On this VM, `harden_audit.sh` will evaluate auditd normally — no SKIP.)*

---

## What "good" looks like this week

- You **backed up** the distro (`wsl --export`), ran a **before** audit, hardened the domains that apply, and ran an **after** audit with a visibly higher score — FAILs eliminated.
- You hardened the **9 domains that run on WSL2 live**, and **documented the auditd domain as platform-N/A** (SKIP) — or ran it once on a VM via the Appendix.
- You can explain **every change** and which week it came from, and justify any remaining WARN (including the WSL time-sync quirk).
- You tested a control, not just set it — e.g. `ufw status` shows default-deny with only the ports you need.
- You pushed **`linux-hardening-lab`** with the runbook, the audit script, before/after **evidence**, and a README that tells the Problem → Proof story — and names the WSL auditd limitation honestly.
- **Level 1 is done.**
