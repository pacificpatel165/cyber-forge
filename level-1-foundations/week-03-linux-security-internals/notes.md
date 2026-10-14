# Week 3 · Linux security internals — my notes

<!-- Personal capture at the top: fill these in your own words as you go.
     Reference sections are below the line. -->

## My capture

### What I learned (in my own words)


### The two audit commands I never want to forget
1.
2.

### The Part C privilege leak — in one sentence (what the real bug was)


### What broke / gotchas (mine)


### Follow-ups / questions for next week


---

# Reference

## 1. Setup (throwaway container)

```bash
docker run -it --rm --name cf-linux ubuntu:22.04 bash   # --rm = self-deletes, reset by re-running
bash setup.sh                                           # installs tools, creates user 'alice'
```
- Nothing persists — break it freely, exit + re-run to reset.
- `bash setup.sh`, not `./setup.sh` (Windows sync strips the execute bit).

## 2. The access decision — the four pieces

| Piece | What it is | Read it with |
| --- | --- | --- |
| Identity | UID / GID (root = UID 0; name is cosmetic) | `id`, `/proc/<pid>/status` |
| Permission bits | `rwx` for user/group/other; octal r=4 w=2 x=1 | `ls -l`, `stat -c '%A %a'` |
| Special bits | SUID 4000 (`s` owner-x), SGID 2000 (`s` group-x), sticky 1000 (`t`) | `ls -l` |
| Capabilities | root split into ~40 pieces (e.g. `CAP_NET_RAW`) | `getcap -r /`, `setcap` |

- First matching class wins: if you're the owner, only owner bits apply (group membership doesn't add).

## 3. The commands that matter

```bash
find / -perm -4000 -type f 2>/dev/null   # every SUID binary (privilege lead #1)
find / -perm /6000 -type f 2>/dev/null   # SUID + SGID
getcap -r / 2>/dev/null                  # file capabilities (privilege lead #2 — most people forget this)
cat /proc/<pid>/status | grep -E 'Uid|Gid|CapEff'   # a process's credentials
lsof -p <pid>                            # its open files/sockets
strace -f -e trace=execve,setuid <cmd>   # its system calls (packet capture for the kernel)
chmod u-s <file>                         # remove SUID — highest-value hardening action
setcap -r <file>                         # remove a capability
```

## 4. SUID — real vs effective UID

- SUID-root binary run by alice: **ruid=1000 (alice), euid=0 (root)**. The **effective** UID decides power.
- Good SUID code drops privilege with `setuid(getuid())` after its one task (`demo/runlog_fixed.c`).
- The classic bug: **SUID + run a program by name + inherited PATH** → caller swaps in their own program → runs as root (`demo/runlog.c`). Fix: remove SUID, or call by absolute path + scrub env.

## 5. Harden-by-design

- `nosuid` mount on `/home`, `/tmp` → SUID ignored there (planted SUID can't escalate).
- `NoNewPrivileges=yes` (systemd) / `no_new_privs` → children can't gain privilege.
- Prefer a **capability** (`setcap cap_net_bind_service+ep`) over SUID for "bind low port" etc.
- Audit with an **allow-list baseline** (`demo/suid_audit.sh`), not a deny-list — flag every outlier.

## 6. STRIDE + AI/ML tie-in

- A loose SUID bit **is** the **E** in STRIDE (Elevation of Privilege) — concrete, not abstract.
- auditd logs `execve`/`setuid` → stable per-host baseline → a new SUID binary or an odd caller is a high-signal anomaly (UEBA). Feeds the Level 3 SIEM + agentic-SOC build. This week = designing that sensor.

## 7. Gotchas

| Symptom | Cause | Fix |
| --- | --- | --- |
| `./setup.sh` → Permission denied | Windows sync strips execute bit | `bash setup.sh` |
| `find ... -perm -4000` prints nothing as non-root | fine — some paths need root to stat | run as root in the container |
| SUID bit set but program still "not root" | binary drops privilege, or `/` mounted `nosuid`, or `no_new_privs` | check mount opts; read the code |
| SUID binary doesn't flip after copying it | `cp` **strips** set-user-ID on the new file (safety) | copy with `install -m 4755` or `cp -p`; `ls -l` the *exact file executed* to confirm the `s` |
| PATH-hijack payload shows `EUID=1000`, not `0`, from a SUID program | **both bash and dash drop set-user-ID privileges on startup** (euid→ruid) — so any shell in the chain neutralises it; a SUID program calling `system()` self-mitigates on Debian/Ubuntu | exploitable pattern that keeps root: SUID prog does a **direct `exec*` of a bare name** (`execlp`), and the payload is a **compiled binary** (a shell-script payload would drop again) |
| World-readable file (604) still `Permission denied` for another user | you need **execute (traverse) on every directory in the path**; the parent dir (e.g. `/root` = `drwx------`) blocks entry | put the file where the user can traverse (`/srv`, `/tmp`), or `chmod o+x` the dir; diagnose with `namei -l <path>` |
| `find /tmp -perm -1000 -type f` returns nothing | the **sticky bit is a *directory* attribute**; on a file it's meaningless/ignored | see it with `ls -ld /tmp`; list sticky dirs with `find / -type d -perm -1000 2>/dev/null` |
| capability demo doesn't bite inside Docker (`ping` works with no `cap_net_raw`; binding port 80 works with no `cap_net_bind_service`) | Docker relaxes the kernel: `ping_group_range` wide open, `ip_unprivileged_port_start=0`; `/proc/sys` is read-only so you can't tighten it | prove capabilities with a **file-permission** one instead — `cap_dac_override` on a copy of `cat` to read a root-only `600` file (works in a container); network caps (`bind80.c`) need a bare host/VM. **Container privilege model ≠ host.** |
| `strace` on a SUID binary (as a normal user) shows no privilege / no setuid | ptracing a SUID binary **disables the SUID** (anti-hijack), and the SUID transition is done by the kernel at `execve`, not via a `setuid()` call | watch the real `euid 0` by running it **without** strace; strace-as-root or on a non-SUID target to study syscalls |
| `getcap -r /` empty on minimal image | stock image has no capability files | expected; test with your own `setcap` binary |
