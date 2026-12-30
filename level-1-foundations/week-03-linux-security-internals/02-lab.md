# Week 3 · Linux security internals — Lab

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> [!IMPORTANT]
> **Start clean, even if you jumped straight to this week.**
> **You need:** Docker. A fresh container is created below.
> From the repo folder, list leftovers from any week, then remove them:
> ```bash
> bash tools/lab-reset.sh          # lists only
> bash tools/lab-reset.sh --yes    # removes what was listed
> ```

> **Everything runs in a throwaway Ubuntu container you own.** Nothing touches your real Windows Subsystem for Linux (WSL) setup, and a reset takes seconds. No external targets, no network attacks — this week is about *seeing* how Linux grants privilege and *auditing* it like a defender.
>
> Each step is a 5–15 minute block with a clear **"you should see this"** result, like Week 1. Do Part A first for quick wins; only then move down the ladder.

![Linux access decision: identity → permission bits → special bits → capabilities](img/access-decision.svg)

---

## Contents

- [Set up the throwaway box (one time, ~5 min)](#set-up-the-throwaway-box-one-time-5-min)
- [Part A — Basic (Tue): watch the permission bits decide (quick wins)](#part-a--basic-tue-watch-the-permission-bits-decide-quick-wins)
  - [A1. The bits change the answer (~10 min)](#a1-the-bits-change-the-answer-10-min)
  - [A2. Read the special bits in `ls -l` (~5 min)](#a2-read-the-special-bits-in-ls--l-5-min)
  - [A3. The sticky bit protects `/tmp` (~5 min)](#a3-the-sticky-bit-protects-tmp-5-min)
  - [A4. Find every SUID binary on the box — one command (~10 min)](#a4-find-every-suid-binary-on-the-box--one-command-10-min)
- [Part B — Intermediate (Wed): build the thing, then watch it from inside (~45 min)](#part-b--intermediate-wed-build-the-thing-then-watch-it-from-inside-45-min)
  - [B1. Build your own SUID program and feel what it does (~15 min)](#b1-build-your-own-suid-program-and-feel-what-it-does-15-min)
  - [B2. A capability instead of SUID (least privilege) (~10 min)](#b2-a-capability-instead-of-suid-least-privilege-10-min)
  - [B3. Watch a process from the inside (~20 min)](#b3-watch-a-process-from-the-inside-20-min)
- [Part C — Advanced (Thu): a misconfiguration leaks privilege — spot it, then fix it (~30 min)](#part-c--advanced-thu-a-misconfiguration-leaks-privilege--spot-it-then-fix-it-30-min)
  - [C1 — Build the target (the vulnerable program)](#c1--build-the-target-the-vulnerable-program)
  - [C2 — Build the weapon (alice's fake `cat`)](#c2--build-the-weapon-alices-fake-cat)
  - [C3 — Run the attack](#c3--run-the-attack)
  - [C4 — Fix it, and prove it's closed](#c4--fix-it-and-prove-its-closed)
- [Part D — Detect & fix, like a defender (Fri): your first audit script (~30 min)](#part-d--detect--fix-like-a-defender-fri-your-first-audit-script-30-min)
- [What "good" looks like this week](#what-good-looks-like-this-week)

---

## Set up the throwaway box (one time, ~5 min)

> **Fastest path** — from your WSL repo, run:
>
> ```bash
> cd ~/MyWorkSpace/AI_Projects/Cyber-Forge/level-1-foundations/week-03-linux-security-internals
> bash start-lab.sh
> ```
>
> It launches the disposable container — grouped under the **cyber-forge** project in Docker Desktop — with this folder mounted read-only at `/lab`, and auto-removes it when you `exit`. Then inside: `bash /lab/setup.sh` and `cp -r /lab/demo ~/demo`. The manual steps below do the same thing by hand.

From your WSL Ubuntu (where Docker runs):

```bash
# A disposable Ubuntu container. --rm means it deletes itself on exit.
# Nothing here is persistent, so you can break it freely and re-run to reset.
docker run -it --rm --name cf-linux ubuntu:22.04 bash
```

Inside the container, install the few tools we need (the base image is minimal):

```bash
apt-get update -qq && apt-get install -y -qq \
  libcap2-bin gcc strace lsof file sudo nano iputils-ping >/dev/null && echo "tools ready"
```

Create an unprivileged user to experiment as — because "what can a *normal* user do?" is the whole question:

```bash
useradd -m -s /bin/bash alice && echo "alice created"
```

> **You should see:** `tools ready` and `alice created`. To reset at any time: `exit` the container (it self-destructs) and run `bash start-lab.sh` again — you're back to a clean box in seconds.
>
> Run `bash setup.sh` instead if you prefer: it does all of the above. (Use `bash setup.sh`, not `./setup.sh` — the Windows-synced tree strips the execute bit.)

---

## Part A — Basic (Tue): watch the permission bits decide (quick wins)

### A1. The bits change the answer (~10 min)

```bash
# Put the file in /srv (a world-traversable dir), NOT /root — see the note below for why.
echo "top secret" > /srv/secret.txt
ls -l /srv/secret.txt               # BEFORE: -rw-r--r-- (default)
chmod 600 /srv/secret.txt           # owner (root) read-write, nobody else
ls -l /srv/secret.txt               # AFTER : -rw------- — verify the change actually took

# Try to read it AS alice
su - alice -c 'cat /srv/secret.txt'
```
> **You should see:** `Permission denied`. Alice is "other" here, and the "other" bits are `---`.

```bash
# Now loosen just the "other read" bit and try again
chmod 604 /srv/secret.txt
ls -l /srv/secret.txt               # AFTER : -rw----r-- — the other-read bit is now on
su - alice -c 'cat /srv/secret.txt'
```
> **You should see:** `top secret`. One bit (the `4` = read-for-other) changed the kernel's answer. Put it back: `chmod 600 /srv/secret.txt`.
>
> **Gotcha worth the detour — why not `/root`?** If you run this in `/root`, alice is denied *even at 604*. Reading a file also needs **execute ("traverse") permission on every directory in its path**, and `/root` is `drwx------` (no `x` for others), so alice can't even enter it — the file's own bits never get consulted. See the whole path at once: compare **`namei -l /root/secret.txt`** with **`namei -l /srv/secret.txt`** and look at the directory rows. That rule — `x` on a directory means "may enter" — is one of the most-missed facts in Linux permissions.

### A2. Read the special bits in `ls -l` (~5 min)

```bash
ls -l /usr/bin/passwd /usr/bin/sudo
```
> **You should see:** an **`s`** where the owner's `x` would be: `-rwsr-xr-x root root ... /usr/bin/passwd`. That `s` is the **SUID (Set User ID)** bit — this is why a normal user can run `passwd` and have it edit root-owned `/etc/shadow`.

### A3. The sticky bit protects `/tmp` (~5 min)

```bash
ls -ld /tmp
```
> **You should see:** `drwxrwxrwt` — the trailing **`t`** is the **sticky bit**. World-writable, but you can only delete your *own* files. Prove it:

```bash
su - alice -c 'echo hi > /tmp/alice_file'      # alice creates a file in /tmp
useradd -m bob
su - bob -c 'rm -f /tmp/alice_file; echo "exit: $?"'
ls -l /tmp/alice_file
```
> **You should see:** bob's `rm` reports a non-zero exit / "Operation not permitted", and `alice_file` still exists. The sticky bit did that.

> **Note — the sticky bit lives on the *directory*, not on files.** That's why `ls -ld /tmp` (the `-d` shows the directory itself) is where you see the `t`, and why `find /tmp -perm -1000 -type f` finds *nothing* — a sticky bit on a file is meaningless and the kernel ignores it. To list the sticky **directories** on the box, search for directories instead: `find / -type d -perm -1000 2>/dev/null` (you'll see `/tmp`, `/var/tmp`, …).

### A4. Find every SUID binary on the box — one command (~10 min)

This is the single most useful audit command of the week:

```bash
find / -perm -4000 -type f 2>/dev/null
```
> **You should see:** a short list — `passwd`, `sudo`, `su`, `mount`, `chsh`, `chfn`, `gpasswd`, `newgrp`. **`-perm -4000`** means "the SUID bit is set." Each of these runs as root when you call it. On a real box, an entry you *don't* recognise here is your first privilege-escalation lead.

Now the capability equivalent:

```bash
getcap -r / 2>/dev/null
```
> **You should see:** at least `/usr/bin/ping cap_net_raw=ep` (setup installs `ping`, the textbook capability example). `getcap -r` recursively lists files that hold **Linux capabilities** (root's powers, split into pieces). On a real host this is the *second* place privilege hides, and most people forget to check it.

---

## Part B — Intermediate (Wed): build the thing, then watch it from inside (~45 min)

### B1. Build your own SUID program and feel what it does (~15 min)

The `demo/whoami_suid.c` file in this folder is a tiny program that just prints the UID it's running as. Compile it, make it SUID-root, and run it as alice:

```bash
cd ~/demo                           # the demo sources you copied in via start-lab.sh
gcc whoami_suid.c -o whoami_suid
ls -l whoami_suid                   # BEFORE: -rwxr-xr-x, no 's' yet
chown root:root whoami_suid         # owner = root — this is what makes SUID mean "root"
chmod 4755 whoami_suid              # 4000 = SUID, 755 = rwxr-xr-x
ls -l whoami_suid                   # AFTER : -rwsr-xr-x — the 's' appeared
install -m 4755 whoami_suid /usr/local/bin/   # 'install' keeps the SUID bit (plain cp strips it!)
ls -l /usr/local/bin/whoami_suid               # confirm the 's' is on the exact file alice runs

# Run it as alice
su - alice -c 'id -u; /usr/local/bin/whoami_suid'
```
> **You should see:** `id -u` prints `1000` (alice's real UID), but the program reports **effective UID 0 (root)**. Same user, same shell — the SUID bit alone flipped the program's privilege. That's the mechanism behind every SUID privilege escalation.
>
> **Why `install -m 4755`, not `cp`?** A plain `cp` makes a new file and **strips the set-user-ID bit** for safety — the copy would be an ordinary `-rwxr-xr-x`, so alice would run it as herself (UID 1000, no flip). Use `install -m 4755` or `cp -p`, and always `ls -l` the *exact file you execute* to confirm the `s`. (This cuts both ways: an attacker's planted SUID won't survive a naive copy, and a restore-from-backup can silently drop a needed bit.)

### B2. A capability instead of SUID (least privilege) (~10 min)

First, the **tool mechanics** on a copy of `ping` (grant → show → remove a capability):

```bash
command -v ping >/dev/null || apt-get install -y -qq iputils-ping
cp "$(command -v ping)" /usr/local/bin/myping
getcap /usr/local/bin/myping          # (empty) — the copy carries no capability
setcap cap_net_raw+ep /usr/local/bin/myping
getcap /usr/local/bin/myping          # cap_net_raw=ep  — one power granted
setcap -r /usr/local/bin/myping       # -r removes ALL capabilities (the flag you were hunting for)
getcap /usr/local/bin/myping          # (empty) again
```
> `setcap` grants, `getcap` shows, `setcap -r` removes. (`remcap`/`delcap` don't exist.)

Now **prove a capability actually gates an action.** Network capabilities won't show it *inside Docker* (see the caveat below), so we use `cap_dac_override` — "bypass file-permission checks" — which containers don't relax. Make a file only root may read, then grant a copy of `cat` the one capability that lets it read anyway:

```bash
# A file only root can read:
echo "classified" > /srv/rootonly.txt
chown root:root /srv/rootonly.txt
chmod 600 /srv/rootonly.txt
ls -l /srv/rootonly.txt                 # -rw------- root root

# A reader binary to carry ONE capability (a copy of cat; the copy has no capability):
cp "$(command -v cat)" /usr/local/bin/mycat
getcap /usr/local/bin/mycat             # (empty)

su - alice -c '/usr/local/bin/mycat /srv/rootonly.txt'   # WITHOUT cap -> Permission denied
setcap cap_dac_override+ep /usr/local/bin/mycat
getcap /usr/local/bin/mycat             # cap_dac_override=ep
su - alice -c '/usr/local/bin/mycat /srv/rootonly.txt'   # WITH cap    -> prints "classified"
setcap -r /usr/local/bin/mycat
su - alice -c '/usr/local/bin/mycat /srv/rootonly.txt'   # removed     -> Permission denied again
```
> **You should see:** alice reads root's `600` file **only while `mycat` holds `cap_dac_override`**. That is a capability doing its job — one scoped power, granted to one file, no SUID and no root. Compare it to B1's SUID, which hands over *all* of root at once. This is also the capability from Advanced question **A3**: `cap_dac_override` bypasses **every** file-permission check, so a binary holding it can read `/etc/shadow` or overwrite `/etc/sudoers` — "almost root."
>
> **Container caveat (a real lesson, not a bug).** `cap_net_raw` (ping) and `cap_net_bind_service` (bind a port <1024) **can't** be demonstrated inside this Docker container, because Docker relaxes the kernel: `cat /proc/sys/net/ipv4/ping_group_range` is wide open and `cat /proc/sys/net/ipv4/ip_unprivileged_port_start` is `0` (no port is privileged), and `/proc/sys` is read-only so you can't tighten them. Those capabilities work on a **bare host or a full VM** (that's what `demo/bind80.c` is for). On a real host (where `ip_unprivileged_port_start` is `1024`) the port demo gates correctly:
>
> ```bash
> # Run this on a bare Linux host or a full VM, NOT inside this container:
> gcc demo/bind80.c -o bind80 && sudo install -m 755 bind80 /usr/local/bin/bind80
> sudo -u nobody /usr/local/bin/bind80                     # FAILS: bind port 80 FAILED: Permission denied
> sudo setcap cap_net_bind_service+ep /usr/local/bin/bind80
> sudo -u nobody /usr/local/bin/bind80                     # OK: bound privileged port 80
> sudo setcap -r /usr/local/bin/bind80                     # FAILS again
> ``` File-permission capabilities like `cap_dac_override` aren't affected by those sysctls, so they prove the point reliably anywhere. The takeaway — **a container's privilege model is not the host's** — is itself core to the Level 4 container-security weeks.
>
> **Also remember:** test as `alice`, not root (root holds every capability, so a root run can never show a file capability mattering); and copying a binary **strips its capabilities**, exactly as it strips SUID.

### B3. Watch a process from the inside (~20 min)

Start a long-running process and inspect it three ways:

```bash
sleep 600 &          # a harmless process that just sleeps 10 min; & runs it in the BACKGROUND so you get your prompt back
PID=$!               # $! = PID (process ID) of the most recent background job; save it so we can target it
echo "inspecting PID $PID"
cat /proc/$PID/status | grep -E 'Uid|Gid|CapEff'   # 1) its credentials, from the kernel
ls -l /proc/$PID/fd                                 # 2) its open file descriptors (files + sockets)
lsof -p $PID 2>/dev/null | head                     # the same, human-readable
kill $PID            # clean up (or it exits on its own after 10 min / when you leave the container)
```
> **What you're actually doing:** `sleep` is only a stand-in for a *live* process to practise on (600 is just "long enough to poke at"). The skill is the three ways to interrogate **any** running process from the outside — in real work you'd point these at `sshd`, a web server, or a suspicious process.
>
> **Reading the output:** `Uid: 0 0 0 0` = real / effective / saved / filesystem UID, all root (you launched it as root). `CapEff: ...a80425fb` = its effective capability bitmask (root's default set here). In `/proc/$PID/fd`, `0 1 2` are stdin/stdout/stderr pointing at your terminal (`/dev/pts/0`); in `lsof`, `txt` is the executable itself, `mem` are shared libraries mapped in, and `cwd`/`rtd` are its current and root directories.

**What `strace` is.** A program can't touch files, the network, or its own identity directly — it must *ask the kernel* through a **system call** (syscall). `strace` sits between the program and the kernel and prints every syscall, with its arguments and its result. See it on a normal command first:

```bash
strace -e trace=openat cat /etc/hostname 2>&1 | head
```
> You'll see `openat(...)` lines — `cat` asking the kernel to open files (libraries, then `/etc/hostname`). The flags: `-e trace=openat` filters to one syscall family (otherwise you'd get hundreds of lines); `2>&1` is needed because strace prints to **stderr**; `head` just trims. That's the whole idea — a live window on the user/kernel boundary.

Now point it at the SUID program:

```bash
su - alice -c 'strace -e trace=execve,setuid,setgid /usr/local/bin/whoami_suid' 2>&1 | grep -E 'execve|setuid|setgid'
```
> **You should see:** just the `execve(...)` and **no `setuid` line** — correct, and two lessons in one: (1) a SUID program never *calls* `setuid()`; the kernel does the privilege change itself during `execve`, because of the SUID bit. (2) You also **can't use strace-as-alice to watch it actually become root** — when an unprivileged user traces (ptraces) a SUID binary, the kernel **disables the SUID** on purpose, so a user can't attach to a root program and hijack it. Under strace it runs as plain alice. To see the real `euid 0`, run it **without** strace, the way you did in B1. (That "tracing drops SUID" rule is itself a security control worth knowing.)

---

## Part C — Advanced (Thu): a misconfiguration leaks privilege — spot it, then fix it (~30 min)

Small scope, your own container. You'll build one classic misconfiguration, watch a normal user turn it into **root** code execution, then close it and prove it's shut.

**The flaw in one sentence:** a SUID-root program that runs another command **by a bare name** (no absolute path) trusts whatever `PATH` the caller supplies — so a normal user can point `PATH` at *their* version of that command, which then runs as root.

### C1 — Build the target (the vulnerable program)

`demo/runlog.c` is SUID-root and runs `cat` by bare name via `execlp("cat", …)`:

```bash
cd ~/demo
gcc runlog.c -o runlog
chown root:root runlog                 # owner root — required for "SUID-root" to mean root
chmod 4755 runlog                      # 4000 = SUID, 755 = rwxr-xr-x
install -m 4755 runlog /usr/local/bin/runlog
touch /var/log/app.log                 # the (empty) log it reads
ls -l /usr/local/bin/runlog            # VERIFY: -rwsr-xr-x  ← the 's' MUST be here
```
> The `s` is the whole point of the target: `runlog` runs as **root** no matter who launches it. No `s` → nothing below will escalate.

Confirm it behaves normally when run honestly:

```bash
su - alice -c '/usr/local/bin/runlog; echo "exit $?"'
```
> **You should see:** nothing (the log is empty) and `exit 0` — the program doing its intended job.

### C2 — Build the weapon (alice's fake `cat`)

As **alice**, create a program literally named `cat` that reports the identity it runs as (a real attacker would spawn a root shell here). It must be a **compiled binary**, not a shell script:

```bash
su - alice -c '
  mkdir -p /home/alice/evil
  cat > /home/alice/evil/cat.c <<EOF
#include <stdio.h>
#include <unistd.h>
int main(void){ printf("[demo] I ran as EUID=%d\n",(int)geteuid()); return 0; }
EOF
  gcc /home/alice/evil/cat.c -o /home/alice/evil/cat
  file /home/alice/evil/cat            # VERIFY: ELF ... executable  (a real binary, not a script)
'
```
> **Why a compiled binary, not `#!/bin/bash`?** A bash payload prints `EUID=1000`, not `0` — because **bash drops set-user-ID privileges on startup** (resets euid→ruid unless run with `-p`). A compiled C program doesn't drop, so it faithfully shows the `euid 0` that `runlog` hands it.

### C3 — Run the attack

alice puts her `evil` directory **first** in `PATH`, so `runlog`'s `execlp("cat", …)` finds *her* `cat` before `/usr/bin/cat`:

```bash
ls -l /usr/local/bin/runlog            # VERIFY the 's' is still present (re-arm if needed: chmod u+s /usr/local/bin/runlog)
su - alice -c 'PATH=/home/alice/evil:$PATH /usr/local/bin/runlog'
```
> **You should see:** `[demo] I ran as EUID=0`. A program meant only to read a log just gave a normal user **root**. The chain: `runlog` (euid 0) → `execlp("cat")` searches `PATH` → finds `/home/alice/evil/cat` first → runs it, and nothing drops the privilege, so her code runs **as root**. The bug was never `cat` — it was **SUID + a bare command name + an inherited PATH**.

### C4 — Fix it, and prove it's closed

```bash
ls -l /usr/local/bin/runlog            # BEFORE: -rwsr-xr-x (the 's')
chmod u-s /usr/local/bin/runlog        # Fix 1 (best): drop the SUID bit it never needed
ls -l /usr/local/bin/runlog            # AFTER : -rwxr-xr-x (no 's')
su - alice -c 'PATH=/home/alice/evil:$PATH /usr/local/bin/runlog'   # the EXACT same attack
```
> **You should see:** `[demo] I ran as EUID=1000`. The identical attack now runs as **alice**, not root — because `runlog` no longer runs as root. **Removing an unnecessary SUID bit is the single highest-value Linux hardening action.**
>
> **Two deeper fixes (defence in depth):** make the program call `cat` by its **absolute path** (`/usr/bin/cat`) and scrub the environment, so `PATH` can't redirect it (`demo/runlog_fixed.c` does both); and mount `/home` and `/tmp` **`noexec`** so a planted binary can't execute at all.

**The two conditions the whole attack needs — miss either and you get `EUID=1000`:**

1. the program actually runs as root (the SUID **`s`**), and
2. nothing in the chain drops that privilege — i.e. a **direct `exec*` of a bare name** *and* a **compiled payload**. (A shell anywhere — `system()`/dash, or a `#!/bin/bash` payload — drops it. You proved all of these the hard way.)

This is STRIDE's **E — Elevation of Privilege** made concrete, and exactly the kind of finding your Week-2 threat model exists to catch.

---

## Part D — Detect & fix, like a defender (Fri): your first audit script (~30 min)

`demo/suid_audit.sh` is a read-only auditor: it lists every SUID/SGID file and every file capability, and flags the ones that aren't on a known-good baseline. Run it:

```bash
install -m 755 ~/demo/suid_audit.sh /usr/local/bin/suid_audit.sh
bash /usr/local/bin/suid_audit.sh
```
> **You should see:** a clean table of SUID/SGID binaries and capabilities, with your planted `runlog`/`whoami_suid` flagged as **NOT in baseline** (if you left them). That flag is exactly what a hardening check or a nightly job should raise.

**Harden, then prove it:**

```bash
# Remove the two demo binaries you planted, then re-audit
rm -f /usr/local/bin/runlog /usr/local/bin/whoami_suid
bash /usr/local/bin/suid_audit.sh
```
> **You should see:** the flagged lines are gone — the box is back to a known-good set. You just did the full defender loop: **enumerate → spot the outlier → remove it → prove it's gone.**

This script is your first piece of automation for the `linux-hardening-lab` repo (your Level 1 portfolio project). Commit it.

---

## What "good" looks like this week

You can look at any Linux box and, in two commands, list everything that can run as root (`find / -perm -4000` and `getcap -r /`), explain *why* each one is there, and spot the one that shouldn't be. That is the core instinct of Linux privilege-escalation defence, and it's the foundation for the real escalation work in Level 3.
