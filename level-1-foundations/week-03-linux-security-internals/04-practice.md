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

## Optional guided room (later, not required)

TryHackMe — **"Linux PrivEsc"** (free room) covers SUID, capabilities, cron, and `sudo` misconfigurations hands-on, on a box the platform gives you permission to use. It's the natural next rep once Level 3 starts. Keep it optional this week — the core drill above is enough to lock in the concepts.

**Rules of engagement (unchanged):** only machines you own (your container) or platforms that grant permission (TryHackMe/Hack The Box). Never test these techniques on your employer's systems, your ISP, or any host you don't own.
