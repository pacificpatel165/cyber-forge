# Week 3 · Linux security internals — Deep dive

> One sitting, ~40 min. The mechanism one layer below the lab, then the AI/ML angle. Links are **optional** — skim this now, follow the links on a revisit.

## The mechanism: what actually happens at `execve`

When you run a SUID binary, the kernel's `execve()` does the privilege change. Each process carries **four** user IDs, not one:

- **real UID (ruid)** — who you are (the launcher).
- **effective UID (euid)** — who the kernel checks permissions against *right now*.
- **saved set-user-ID (suid)** — a stash so a program can drop and later regain privilege.
- **filesystem UID (fsuid)** — used only for filesystem checks (a historical detail).

On `execve` of a SUID-root file, the kernel copies the file owner's UID (0) into **euid** and **suid**, leaving **ruid** as the caller. That gap — `ruid=1000, euid=0` — is the whole SUID mechanism. A well-written SUID program does its one privileged action and then **permanently drops** privilege with `setuid(getuid())` (sets all of ruid/euid/suid back to the real user), which is exactly what `demo/runlog_fixed.c` does. A careless one keeps euid=0 while running attacker-influenced code — the vulnerability you built in Part C.

**Capabilities** are the modern refinement. Instead of the binary euid being 0, the kernel attaches a **capability set** to the file (permitted/effective/inheritable) and, at `execve`, computes the process's capabilities from the file's sets and the process's **bounding set**. `CAP_NET_RAW=ep` means "permitted + effective: may open raw sockets," and nothing else. The binary never becomes root; it holds one key, not the whole keyring. This is why modern `ping` is capability-based, not SUID.

Two hardening mechanisms worth knowing by name:
- **`no_new_privs`** — a process flag that says "no child of mine can ever gain privilege via SUID/capabilities again." systemd sets it with `NoNewPrivileges=yes`.
- **`nosuid` mount option** — mount `/home`, `/tmp`, removable media with `nosuid` and the SUID bit is **ignored** on anything there, so a planted SUID binary simply can't escalate.

## The AI/ML angle: privilege escalation as a detectable signal

This is where your edge shows. Privilege misuse leaves telemetry, and telemetry is what anomaly detection eats — the same shape as NetMind's network-metrics pipeline, pointed at host security events instead.

- **The data.** The Linux audit subsystem (**auditd**) can log every `execve`, every `setuid`, and every access to sensitive files. Add a rule to watch SUID execution and you get a per-event stream: who, which binary, parent process, timestamp.
- **The baseline.** On a given host, the set of SUID binaries executed, and *who* executes them, is remarkably stable day to day — exactly the kind of low-entropy signal an unsupervised model (or even a simple frequency baseline, like your Week-2 z-score detector) handles well.
- **The anomaly.** A *new* SUID binary appearing, or a known one executed by an unusual user / from an unusual parent (a web-server process suddenly spawning a SUID shell), is a high-signal privilege-escalation indicator. This is a textbook feature for **UEBA (User and Entity Behaviour Analytics)**.
- **Where it goes in this course.** Level 3 ships these events into Elastic (your SIEM), writes detection rules for them, and then has the agentic-SOC build triage them. This week is the *sensor design*: you now know which events matter and why.

**One honest caveat:** detection is the backstop, not the fix. The audit stream tells you a loose SUID bit was *abused*; removing the bit (Part C/D) means there was nothing to abuse. Defence-in-depth uses both — prevent with least privilege, detect the residual with telemetry.

## Optional links (follow on a revisit)
- `man 7 capabilities` — the authoritative capability list (read it in the container: `man 7 capabilities`).
- `man 2 execve` and `man 2 setuid` — the credential transition, from the source.
- GTFOBins (gtfobins.github.io) — a catalogue of how ordinary binaries become privilege-escalation tools when SUID/`sudo`-allowed. Read it as a **defender's checklist** of what to keep off your SUID list.
