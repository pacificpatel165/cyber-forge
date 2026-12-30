# Week 3 · Linux security internals — Theory

👉 **[Visual recap](visual-lesson.html)**: one story, the diagrams and quick patterns. Open it in a browser or with Live Preview.

> 45 minutes, Monday. Only the theory you need to make this week's labs make sense. Every idea gets a networking analogy, because you already reason this way about devices.

---

## Contents

- [The one question Linux answers a million times a second](#the-one-question-linux-answers-a-million-times-a-second)
- [1. Identity: UID and GID](#1-identity-uid-and-gid)
- [2. The permission bits: rwx for user / group / other](#2-the-permission-bits-rwx-for-user--group--other)
- [3. The three special bits — where this week lives](#3-the-three-special-bits--where-this-week-lives)
  - [SUID — Set User ID (octal 4000)](#suid--set-user-id-octal-4000)
  - [SGID — Set Group ID (octal 2000)](#sgid--set-group-id-octal-2000)
  - [Sticky bit (octal 1000)](#sticky-bit-octal-1000)
- [4. Capabilities: root split into small pieces](#4-capabilities-root-split-into-small-pieces)
- [5. Seeing what a process is actually doing](#5-seeing-what-a-process-is-actually-doing)
- [The through-line to the rest of the course](#the-through-line-to-the-rest-of-the-course)

---

## The one question Linux answers a million times a second

Every time a process touches a file, the kernel asks: **"is this allowed?"** Everything this week is just the pieces of that decision. Learn the pieces and privilege escalation stops being magic — it becomes "someone left one of these pieces loose."

## 1. Identity: UID and GID

- **UID** = **User ID**, a number. `root` is UID 0. Your user is usually UID 1000. The *name* (`root`, `prashant`) is cosmetic; the kernel only sees the number.
- **GID** = **Group ID**, the primary group of a process, plus a list of supplementary groups.
- A running process carries a set of these IDs as its credentials. The file carries an owner UID and a group GID.

*Networking analogy:* this is the identity on a NETCONF (Network Configuration Protocol) session — the session is bound to a user, and everything it's allowed to do is decided from that identity, not from what it claims in the payload.

## 2. The permission bits: rwx for user / group / other

Every file has nine permission bits, shown by `ls -l` as `rwxr-xr--`:

| Who | Bits | Meaning on a file | Meaning on a directory |
| --- | --- | --- | --- |
| **u** (user/owner) | first `rwx` | read / write / execute the file | list / create-delete / enter (`cd`) |
| **g** (group) | middle `rwx` | same, for members of the file's group | same |
| **o** (other) | last `rwx` | same, for everyone else | same |

Written as **octal**: r=4, w=2, x=1. So `rwxr-xr--` = `754`. `chmod 640 f` = owner read-write, group read, others nothing.

The kernel checks them in order: **if you're the owner, only the owner bits apply** — then group, then other. Being in the group does *not* add to owner rights; the first matching class wins.

## 3. The three special bits — where this week lives

Above the nine bits sit three more, and these are the security-interesting ones.

### SUID — Set User ID (octal 4000)

When an executable has the **SUID** bit set, it runs with the **file owner's** UID, not the caller's. A SUID-root program run by your normal user runs *as root* for its lifetime. That is exactly how `passwd` lets you change `/etc/shadow` (root-owned) without being root.

`ls -l` shows an **`s`** in the owner-execute slot: `-rwsr-xr-x`.

This is the single most abused bit in Linux privilege escalation: a SUID-root program that can be tricked into running your command hands you root. The whole defensive game is *knowing which SUID binaries exist and why.*

### SGID — Set Group ID (octal 2000)

Same idea for the **group**: a SGID executable runs with the file's group; a SGID *directory* makes new files inside inherit that directory's group (used for shared team folders). Shows as **`s`** in the group-execute slot.

### Sticky bit (octal 1000)

On a directory, the **sticky bit** means "you can only delete files you own, even if the directory is world-writable." That's why anyone can write to `/tmp` but can't delete each other's files. Shows as **`t`** on the directory: `drwxrwxrwt`.

*Networking analogy:* SUID is a **privilege-escalation-by-design door**, like a management-plane operation that runs as a service account rather than the caller. Safe only if the door can't be pushed open to do something other than its one job — the same reasoning you used for NetMind's approval gate.

## 4. Capabilities: root split into small pieces

Historically a program was either root (can do everything) or not (can do almost nothing). **Linux capabilities** break "all of root's power" into ~40 separate permissions a binary can hold *without* being full root.

Examples:
- `CAP_NET_BIND_SERVICE` — bind a port below 1024 (what a web server needs, and *only* that).
- `CAP_NET_RAW` — craft raw packets (what `ping` needs; this is why `ping` no longer needs to be SUID-root on modern systems).
- `CAP_SYS_ADMIN` — the "almost root" catch-all; treat it as nearly equal to root.

You read a binary's capabilities with **`getcap`** and set them with **`setcap`**.

*Why it matters defensively:* a capability is **least privilege done right** — give `ping` the one power it needs instead of all of root. But a dangerous capability (`CAP_SYS_ADMIN`, `CAP_DAC_OVERRIDE`) on the wrong binary is as good as SUID-root. So your audit this week checks **both** SUID files and file capabilities.

*Networking analogy:* capabilities are **NACM (Network Access Control Model) rules** — instead of "admin or nothing," you grant the exact RPC/paths a role may touch. You already design with this; Linux capabilities are the same principle for a single binary.

## 5. Seeing what a process is actually doing

Three read-only tools, used all week to *observe* rather than attack:

- **`/proc`** — a virtual filesystem where every process is a directory `/proc/<pid>/`. Inside: `status` (its UIDs/GIDs and capabilities), `cmdline`, `environ`, `fd/` (open file descriptors). The kernel's own view of the process, as plain files.
- **`lsof`** — **list open files**: which process has which file, socket, or device open. (On Linux "everything is a file," so this shows network sockets too.)
- **`strace`** — **trace system calls**: every request the process makes to the kernel (`open`, `read`, `execve`, `setuid`…). This is how you *see* a SUID program drop or keep its privileges.

*Networking analogy:* `strace` is a **packet capture for the kernel boundary** — instead of watching bytes on the wire, you watch every call the program makes across the user/kernel line. Same skill, different boundary.

## The through-line to the rest of the course

Week 2 you asked "what can go wrong?" on a design. This week you see the mechanism one layer down: **Elevation of Privilege** (the E in STRIDE) is not abstract — it's a loose SUID bit or an over-broad capability. In Level 3 (Weeks 25–40) you'll escalate on a full lab box; this week builds the eyes to see it coming and the audit script to catch it.
