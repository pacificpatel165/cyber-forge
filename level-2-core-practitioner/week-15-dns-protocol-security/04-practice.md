# Week 15 · DNS & protocol security — Practice session

> Time: ~30–45 min. One guided drill, one from-memory drill. DNS spoofing is lab-only; SNMP is safe anywhere you own.

## Do this

- [ ] **Guided — pick one:** TryHackMe **"DNS in Detail"** (`tryhackme.com/room/dnsindetail`, the record types + resolution flow) or the **SNMP** enumeration task in the "Network Services" rooms. Both are legal, provided targets. If you prefer, do the Cloudflare DoH/DNSSEC explainers and confirm `dig +dnssec` on your own box.
- [ ] **From-memory drill (no notes).** Two short halves:
  - **DNS (on the VM lab):** ARP-MITM `.30` (Week 14), spoof `bank.example.com → 192.168.56.10` with bettercap, prove it with `dig +short` on `.30`, capture and confirm `dns_monitor.py` flags the conflict; then switch `.30` to **DoT** and show the spoof now fails.
  - **SNMP (lab or container):** stand up `snmpd` with `rocommunity public`, `snmpwalk -v2c -c public` it and read `system`, sniff the capture and find the word `public`; then reconfigure to **SNMPv3 authPriv** and show the `-v2c -c public` read now fails.
- Write both attacks and both fixes into `notes.md`, in your own words.

## Success criteria

Unaided, you can: spoof a DNS name through an on-path MITM, detect it by the conflicting-IP signature, and **break the attack** by encrypting the victim's DNS (DoT); and you can read a device's MIB over `community public`, prove the community is cleartext on the wire, and lock it to **SNMPv3 authPriv**. Bonus: explain in two sentences why a correct TLS cert makes a DNS spoof fail loudly.

## Optional — revisit later

- [ ] *Optional:* set up **NETCONF over SSH** on a target (or revisit your own NMS notes) and contrast its security model with SNMPv3 — ties your production experience to the architect view.
- [ ] *Optional:* read about **DNS tunneling / exfiltration** (iodine, dnscat2) — you'll build detection for it in Level 3; just understand the shape now.

## Blockers / notes

-
