# Week 14 · Layer-2 & LAN attacks — Deep dive

> Optional but recommended. One layer below the lab: the packet formats, the relay mechanics, and the AI/ML angle.

## The mechanism underneath

![ARP spoofing turns a direct path into a man-in-the-middle](img/arp-spoofing-mitm.svg)

**ARP is stateless, and that's the whole bug.** An ARP packet is tiny: an **opcode** (`1` = who-has request, `2` = is-at reply), plus sender/target IP and MAC. RFC 826 hosts are **stateless** about it — they don't track which requests they sent, so they accept a reply (`op=2`) even if they never asked. A **gratuitous ARP** — a reply sent to the broadcast address announcing "IP X is at MAC Y" — was designed for good reasons (announce a new IP, update caches after a failover), but nothing checks it's true. So the attacker's forged `is-at` (you verified its exact fields with `craft_arp.py`: `op=is-at, psrc=gateway, hwsrc=attacker`) is indistinguishable, to the victim, from a legitimate one. The cache entry it creates ages out in minutes — which is why a real attack **floods** the reply continuously to keep the lie fresh (the `FLOOD` your monitor counted).

**The MITM relay.** Once both caches are poisoned, frames meant for the gateway arrive at the attacker's NIC. With `ip_forward=1`, the Linux kernel **routes them onward** to the real gateway (and the return path back), so the attacker is a transparent bridge: the victim's TCP connections stay up, latency barely moves, and every byte is copyable in between. Turn forwarding **off** and the same poisoning becomes a **denial of service** — the packets dead-end. Same attack, two outcomes, one sysctl apart.

**DHCP's packet, and the two attacks on it.** A DHCP exchange rides UDP 67/68 inside a **BOOTP** frame; the action is in the **options**: `53` (message type: Discover/Offer/Request/Ack), `50` (requested IP), `51` (lease time), `54` (server identifier), `3` (router/gateway), `6` (DNS). **Starvation** sends a storm of Discovers each with a fresh **`chaddr`** (client MAC — `RandMAC()` in the demo), so the server burns one lease per fake MAC until option-`50` requests can't be satisfied. **Rogue DHCP** is a *race*: the attacker's server answers the Discover with an Offer whose option `3`/`6` point at **itself**; if its Offer arrives first, the victim configures the attacker as gateway and DNS — a MITM established at join time, no ARP needed.

**VLAN hopping, briefly.** An 802.1Q tag is 4 bytes carrying a 12-bit **VLAN ID**. Two classic hops: **switch-spoofing** — an access port left with auto-trunk negotiation (DTP) on is tricked into becoming a trunk, giving the attacker all VLANs; and **double-tagging** — the attacker stacks two tags, the first switch strips the outer and forwards the frame with the inner tag into a VLAN it shouldn't reach. Both are *configuration* failures, which is why "disable DTP, set a dedicated native VLAN, lock access ports" is the fix.

**How DAI actually validates.** DHCP snooping watches the DORA exchanges and builds a **binding table**: *IP ↔ MAC ↔ switch-port ↔ VLAN*, the ground truth of who legitimately owns which address on which port. **Dynamic ARP Inspection** then intercepts every ARP on untrusted ports and **checks it against that table** — if an ARP claims "IP X is at MAC Y" but the binding says IP X belongs to a different MAC/port, the switch drops it. That dependency is why snooping must exist before DAI means anything: DAI is only as trustworthy as the table snooping built.

## Trade-offs an architect must weigh

- **Static ARP doesn't scale.** Pinning entries defeats spoofing on one host but is unmanageable across a fleet — which is the entire reason DAI exists (central, dynamic, switch-enforced).
- **DAI needs snooping needs DHCP.** The control stack assumes DHCP-assigned addresses; statically-addressed servers need static DAI bindings, or they break. Enabling these on a live network without planning the trust-port and static-binding map causes outages — a real operational risk.
- **802.1X is powerful and heavy.** Authenticating every port stops rogue devices cold, but needs RADIUS, a PKI or credential store, and a plan for printers/IoT that can't speak it (MAB fallback, which weakens it). Security vs operability.
- **Encryption doesn't fix Layer 2.** TLS/SSH protect *content*, but ARP spoofing still delivers DoS, metadata exposure and downgrade attempts — so you harden L2 *and* encrypt, never one instead of the other.

## Further reading

- [RFC 826 — the ARP protocol (why it's stateless)](https://www.rfc-editor.org/rfc/rfc826)
- [Cisco — DHCP Snooping & Dynamic ARP Inspection](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-x/configuration_guide/sec/b_17x_sec_9300_cg/configuring_dynamic_arp_inspection.html)
- [MITRE ATT&CK — Adversary-in-the-Middle: ARP Cache Poisoning (T1557.002)](https://attack.mitre.org/techniques/T1557/002/)
- [Scapy — crafting ARP/DHCP (the demo's library)](https://scapy.readthedocs.io/)

## AI/ML angle

**Defensive ML — and it runs on telemetry you've literally built.** The signals for L2 attacks are cheap, structured and high-signal: a **new MAC appearing on a port**, an **IP↔MAC binding that changes**, **MAC-count-per-port** spiking (flooding/starvation), **DHCP Discover rate** spiking, **gratuitous-ARP rate** per host. Every one of these is pullable from managed switches by **SNMP and NETCONF/YANG** — the exact NMS telemetry pipeline you built at scale. So "ML-driven L2 anomaly detection" is, for you, mostly feature engineering on data you already know how to collect: baseline the normal binding table and per-port MAC churn, then score deviations. The scan-detection and flow-anomaly habits from Weeks 12–13 extend straight down to Layer 2 — keep the ARP/DHCP captures as labelled training data alongside the flow logs.

**AI-augmented SOC — correlate the layers.** An ARP-spoofing alert is far more convincing when an LLM-assisted triage step **correlates it with the second-order effects**: right after `arp_monitor` fires, the victim's flows (Week 13 `conn.log`) start traversing a new next-hop, latency shifts, maybe a cleartext session appears that normally wouldn't. A model that stitches "L2 binding change → L3 flow re-route → new credential exposure" into one narrative turns three weak signals into one strong incident. **The guardrail (OWASP LLM Top 10 / agent authorisation):** ARP/DHCP packets are attacker-controlled input — the triage agent **summarises and correlates, it never acts** (never auto-shuts a port, never pushes a switch config) on its own, because a crafted MAC or DHCP option is exactly the kind of injected data an attacker would plant to steer an over-trusted agent. Read-only enrichment; a human authorises the port-shutdown. Same boundary as Weeks 12–13, now at Layer 2.
