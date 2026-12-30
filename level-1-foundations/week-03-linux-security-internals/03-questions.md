# Week 3 · Linux security internals — Questions

Answer without looking first, then click **Show … answers** under each level to check. Write your answer under each question first.

## 🟩 Basic (recall + understanding)
1. What does the **SUID (Set User ID)** bit do when set on an executable, and what single character in `ls -l` shows it?
2. Write the octal and the `rwx` string for: owner read-write-execute, group read-execute, others nothing.
3. What is the **sticky bit** on a directory for, and where do you meet it every day?
4. In one line: what is a **Linux capability**, and how is it better than making a program SUID-root?
5. Which one command lists every SUID file on a host, and what does `-perm -4000` mean?

<details><summary>🟩 Show Basic answers</summary>

1. The program runs with the **file owner's** UID (so a root-owned SUID binary runs as root) regardless of who launches it. Shown by an **`s`** in the owner's execute position, e.g. `-rwsr-xr-x`.
2. Octal **750**, string **`rwxr-x---`** (r=4, w=2, x=1 → owner 7, group 5, other 0).
3. It stops users deleting files they don't own in a shared, world-writable directory. You meet it on **`/tmp`** (`drwxrwxrwt`).
4. A capability is **one slice of root's power** (e.g. `CAP_NET_RAW` = craft raw packets) granted to a binary on its own. Better because it's **least privilege** — the binary gets only the one power it needs, not all of root.
5. `find / -perm -4000 -type f 2>/dev/null`. `-perm -4000` means "the SUID bit is set" (the leading `-` means "these bits are set", ignoring the rest).

</details>

## 🟦 Mid (apply + analyse — scenario based)
1. A normal user runs a SUID-root program. `id -u` prints `1000`, but inside the program `geteuid()` returns `0`. Explain the difference between **real** and **effective** UID here, and which one decides what the program may do.
2. You find `/usr/local/bin/backup` is SUID-root and internally runs `tar` **by name**, not by full path. Why is that dangerous, and what is the one-line fix that removes the risk without touching the code?
3. You want to let a monitoring binary open a raw socket but you refuse to make it SUID-root. What do you run, and how do you verify it worked?
4. Give the three commands to inspect a running process's **credentials**, **open files**, and **system calls**, and say what each one reveals.

<details><summary>🟦 Show Mid answers</summary>

1. **Real UID** = who launched the process (1000, alice). **Effective UID** = the identity the kernel uses for permission checks (0, root), set because the SUID bit copied the owner's UID into the effective UID at `execve`. The **effective** UID decides what the program may do.
2. Because a SUID-root program that runs a command by name trusts the caller's **`PATH`** — the user can put their own `tar` earlier in `PATH` and have it run **as root**. One-line fix: **`chmod u-s /usr/local/bin/backup`** (remove the SUID bit) if it doesn't truly need root; otherwise call `tar` by absolute path and scrub the environment in the code.
3. `setcap cap_net_raw+ep /path/to/binary`, then verify with `getcap /path/to/binary` (expect `cap_net_raw=ep`). No SUID, no root.
4. `cat /proc/<pid>/status` — the process's real/effective UIDs/GIDs and capability masks. `lsof -p <pid>` — every file, socket and device it has open. `strace -p <pid>` (or on launch) — every system call it makes to the kernel.

</details>

## 🟪 Advanced (design + evaluate — architect level)
1. You're hardening a fleet. Argue why an **allow-list (baseline) of SUID binaries and capabilities**, checked on every host, beats a deny-list of "known bad" binaries. Tie it to a control you already use in networking.
2. A developer wants to ship a SUID-root helper so their web app can bind port 443 and read a protected cert. Propose a design that gives them **neither** SUID **nor** full root, and name every mechanism involved.
3. Your audit finds a binary with `CAP_DAC_OVERRIDE`. Explain in blast-radius terms why this is almost as serious as SUID-root, and what evidence in `/proc` or logs would tell you it was abused.
4. Relate this week to STRIDE and to NetMind: which STRIDE letter is "a loose SUID bit," and how does an over-scoped Linux privilege on the config-push executor map to the residual risk you documented in Week 2?

<details><summary>🟪 Show Advanced answers</summary>

1. The set of binaries that *should* run with privilege is small, known, and changes rarely, so an **allow-list** flags every unexpected addition (an attacker's new SUID binary, a careless `chmod`) as an outlier. A deny-list only catches names you already thought of and misses anything novel. It's the same logic as **default-deny egress / NACM (Network Access Control Model)**: enumerate what's allowed and reject the rest, rather than chasing a list of bad things.
2. Give the service binary **`CAP_NET_BIND_SERVICE`** (bind <1024) via `setcap` — no SUID, no root — and read the cert through **file ownership/group** (cert owned by a `tls-certs` group, binary's service user in that group, file mode `640`). Mechanisms: Linux capabilities, a dedicated service user (systemd `User=`), group-based file permissions, and optionally `AmbientCapabilities=` in the unit. Result: least privilege, no SUID, no root.
3. `CAP_DAC_OVERRIDE` bypasses **all** file read/write/execute permission checks, so the holder can read `/etc/shadow`, overwrite `/etc/sudoers`, or modify any binary — a path to full root. Evidence: `/proc/<pid>/status` showing the capability in `CapEff`; audit/`auditd` records of the binary opening files far outside its job (e.g. `/etc/shadow`); unexpected writes to root-owned paths.
4. It's **E — Elevation of Privilege**. On NetMind, the config-push executor that can't have its credential scoped per-leaf is the same shape as a Linux process holding more privilege than its task needs: the extra privilege is the blast radius. In Week 2 you accepted that residual E risk and made the **human approval gate + immutable audit log** the load-bearing compensating controls — the OS-level equivalent is removing the SUID bit / narrowing the capability so the privilege never exists to be abused.

</details>
