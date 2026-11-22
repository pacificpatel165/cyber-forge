# Week 14 · Layer-2 & LAN attacks — Practice session

> Time: ~30–45 min. One guided drill, one from-memory drill. **Lab-only — these attacks are disruptive and illegal off your own network.**

## Do this

- [ ] **Guided room — TryHackMe "ARP" / "Layer 2 MAC Flooding & ARP Spoofing" (free tiers).** Good options: `tryhackme.com/room/layer2` (L2 attacks) or the Wireshark/ARP tasks in the networking path. They demonstrate ARP poisoning and MAC flooding against targets THM provides — legal practice. Work the ARP-spoofing section.
- [ ] **From-memory drill on YOUR lab (no notes).** All three VMs up; snapshot first. Without looking at `02-lab.md`:
  1. On `.30`, record the gateway's real MAC (`ip neigh show 192.168.56.1`).
  2. On Kali, enable `ip_forward`, then `arpspoof` both directions between `.30` and `.1`.
  3. Confirm on `.30` that the gateway now resolves to **Kali's** MAC.
  4. Capture on Kali and have `.30` log in to Metasploitable's FTP — recover the `USER`/`PASS` from the MITM capture.
  5. Pin a **static ARP** entry on `.30` and show the spoof no longer moves it.
  6. Run `arp_monitor.py` on an ARP capture and confirm it alerts; write both the attack and the two defences (static ARP + which switch control) into `notes.md`.

## Success criteria

Unaided, you can establish an ARP-spoof MITM between two lab hosts, prove it by the changed ARP cache, capture a credential that was never sent to you, **detect** it with `arp_monitor.py`, and **defeat** it with a static ARP entry — and name the switch control that fixes each L2 attack at scale. Bonus: exhaust a small DHCP pool with a starvation flood and explain rogue DHCP in two sentences.

## Optional — revisit later

- [ ] *Optional:* try `bettercap` instead of `arpspoof` — its `net.probe`, `arp.spoof` and `net.sniff` modules are the modern all-in-one; worth knowing for Level 3.
- [ ] *Optional:* read how **802.1X** + RADIUS actually authenticates a port — you'll meet it again in the zero-trust architecture week (Level 5).

## Blockers / notes

-
