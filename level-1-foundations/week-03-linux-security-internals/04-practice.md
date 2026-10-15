# Week 3 · Linux security internals — Practice

> One sitting, ~45 min. A short from-memory drill you can do entirely in your throwaway container, plus **one optional** guided room. Do the drill; the room is a bonus for later.

## Core drill — from memory, in the container (~30 min)

Spin up a fresh box (`docker run -it --rm ubuntu:22.04 bash`, then `bash setup.sh`) and do these **without looking at the lab file**. Check yourself against the hint only after you've tried.

1. **List every binary that can run as root on this host.** _(hint: two commands — one for SUID, one for capabilities)_
2. **Prove the SUID bit matters.** Make any file SUID-root, run it as `alice`, and show that its effective UID is 0 while her real UID is 1000. _(hint: the `whoami_suid` demo, or `id`/`geteuid`)_
3. **Close a privilege leak and prove it's closed.** Take any SUID binary you added, remove the bit, and show it no longer runs as root. _(hint: `chmod u-s`, then re-check `ls -l` and re-run)_
4. **Audit and flag.** Run `suid_audit.sh`, point at the one line that is NOT in the baseline, and say in one sentence why it's flagged.
5. **Write the one-paragraph finding** you'd hand a team: "This host has an unexpected SUID binary at X; it allows Y; remove it with Z."

> **Done when:** you did all five from memory and step 5 reads like a real audit note.

<details><summary>Show model answers</summary>

**1. List everything that can run as root.** Two commands — SUID/SGID files, then file capabilities:
```bash
find / -perm /6000 -type f 2>/dev/null     # SUID (4000) + SGID (2000) files
getcap -r / 2>/dev/null                     # files holding Linux capabilities
```
Together these are the complete "what can gain privilege here" list.

**2. Prove the SUID bit matters** (test as a NON-root user — root would show 0 either way):
```bash
gcc whoami_suid.c -o whoami_suid
chown root:root whoami_suid && chmod 4755 whoami_suid
install -m 4755 whoami_suid /usr/local/bin/    # 'install' keeps the SUID bit; plain cp strips it
su - alice -c 'id -u; /usr/local/bin/whoami_suid'
```
`id -u` prints **1000** (alice's real UID) but the program reports **effective UID 0** — the SUID bit (owner root) flipped its effective identity to root.

**3. Close the leak and prove it:**
```bash
chmod u-s /usr/local/bin/whoami_suid
ls -l /usr/local/bin/whoami_suid               # -rwxr-xr-x — the 's' is gone
su - alice -c '/usr/local/bin/whoami_suid'     # now effective UID 1000
```
The leak is closed because the binary no longer runs as root.

**4. Audit and flag.** Example flagged line and the one-sentence reason:
```
/usr/local/bin/whoami_suid   -rwsr-xr-x   >>> NOT in baseline — review
```
It's flagged because it is a **SUID-root binary that isn't on the known-good baseline** of expected SUID files — i.e. an unapproved local privilege-escalation path that a human must justify or remove.

**5. The one-paragraph finding (model):**

> **Unexpected SUID-root binary (Severity: High — local privilege escalation).** A baseline SUID/SGID audit of host `<hostname>` found an unapproved set-user-ID-root executable at **`/usr/local/bin/whoami_suid`** (`-rwsr-xr-x`, owned `root`), not part of the host's known-good baseline. Because the setuid bit is set on a root-owned file, **any local user who can execute it runs it with effective UID 0 (root)** — an unsanctioned local privilege path; the risk is the pattern (a bug in, or tampering with, any SUID-root binary yields root), not this specific tool. **Remediation:** confirm it has no documented need to run as root; if not, strip the privilege with **`chmod u-s /usr/local/bin/whoami_suid`** (or `rm -f` it if it serves no purpose) — if it *is* required, document the justification and add it to the baseline. **Verify:** `ls -l` now shows `-rwxr-xr-x` (no `s`) and a re-run of `suid_audit.sh` no longer flags it.

*The shape to reuse for every finding: **where** (asset + path) → **what** (the observation) → **so what** (impact + why it matters) → **severity** → **fix + verify**.*

</details>

## Optional guided room (later, not required)

TryHackMe — **"Linux PrivEsc"** (free room) covers SUID, capabilities, cron, and `sudo` misconfigurations hands-on, on a box the platform gives you permission to use. It's the natural next rep once Level 3 starts. Keep it optional this week — the core drill above is enough to lock in the concepts.

**Rules of engagement (unchanged):** only machines you own (your container) or platforms that grant permission (TryHackMe/Hack The Box). Never test these techniques on your employer's systems, your ISP, or any host you don't own.
