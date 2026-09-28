# Week 1: Build and isolate the lab — Practice

> Time: ~30–45 min. The point of practice is to do it **without** copying from the lab file. Muscle memory now saves you hours later.

## Drill 1 — From-scratch rebuild, from memory (target: under 10 min)
Tear everything down, then rebuild and prove isolation **without looking at `02-lab.md`**. Time yourself.

```bash
# 0) Tear down (start clean)
docker rm -f cf-kali cf-target 2>/dev/null; docker network rm cf-lab-net 2>/dev/null

# --- now, from memory, do all of this ---
# 1) create the isolated network
# 2) start cf-target (Ubuntu running sshd on port 22)
# 3) start cf-kali (Kali, kept alive) and install nmap + tcpdump
# 4) prove: kali can ping cf-target by name
# 5) prove: `docker port cf-target` shows nothing (no LAN exposure)
```
**Pass criteria:** both boxes up, ping works, `docker port` empty — in under 10 minutes. If you stalled on a step, that's the step to re-read, then run the drill again tomorrow.

## Drill 2 — Capture and read (target: 10 min)
```bash
# Capture a connect scan and answer THREE questions from the capture alone:
docker exec -d cf-kali sh -c "tcpdump -i eth0 -w /tmp/p.pcap host cf-target"; sleep 1
docker exec -it cf-kali nmap -sT -p20-30 cf-target
docker exec -it cf-kali pkill tcpdump
docker exec -it cf-kali tshark -r /tmp/p.pcap
```
Answer from the packets (not from nmap's summary):
1. Which port completed a full 3-way handshake? (→ that port is **open**; which service?)
2. Which ports answered `SYN → RST`? (→ **closed**)
3. How would the picture differ if a port were **filtered** by a firewall? (predict, then test by imagining no reply at all)

## Drill 3 — Break it, then restore from your snapshot (target: 5 min)
```bash
# Break the target on purpose
docker exec -it cf-target sh -c "rm -f /etc/ssh/sshd_config; echo broke it"
# ...prove it's broken (re-scan: port 22 may drop), then restore from the image you committed:
docker rm -f cf-target
docker run -d --name cf-target --network cf-lab-net cf-target:clean /usr/sbin/sshd -D
```
This is the container form of "snapshot → break → revert". If you didn't run `docker commit cf-target cf-target:clean` in the lab, do it first.

## Drill 4 — Explain it back (target: 10 min, write in `notes.md`)
In your own words, no notes:
- Draw the three network modes and mark, for each, "reach out?" and "reach in?".
- Why must a vulnerable target never be **bridged**?
- What does `--internal` change, and why can't you use it during setup?

## Optional guided room (supplement, not a replacement)
If you want a hosted playground on top of the drills:
- **TryHackMe → "Intro to Networking"** and **"Linux Fundamentals Part 1"** (free): https://tryhackme.com/hacktivities — reinforces the CLI and the network view from a security angle.
- Only platforms that grant permission. Never point these tools at anything you don't own.

## Success criteria for the week
- [ ] Drill 1 done from memory in < 10 min.
- [ ] From a capture alone, you can point to "this port is open" and "this port is closed".
- [ ] You restored a broken target from a committed image.
- [ ] The three network modes are explained in your own words in `notes.md`.
