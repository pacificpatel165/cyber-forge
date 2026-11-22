# Week 14 · Layer-2 & LAN attacks — Questions

Answer from memory first, writing under each question. Then expand the key under each level.

## Basic (recall + understanding)

1. In one sentence, why is **ARP spoofing** possible at all? What property of ARP does it exploit?
2. Describe DHCP's **DORA** exchange in four words, and name the two attacks that abuse it.
3. What single observation in an ARP capture is the clearest sign of a poisoning attack?

<details><summary>Show Basic answers</summary>

1. ARP has **no authentication** and hosts accept **unsolicited** replies — so an attacker can simply announce "this IP is at my MAC" and every host caches the lie. (It exploits ARP's trust-by-default design.)
2. **Discover → Offer → Request → Ack.** The two attacks: **DHCP starvation** (flood Discovers from fake MACs to exhaust the address pool — a DoS) and **rogue DHCP** (run your own server and Offer victims a poisoned gateway/DNS).
3. **One IP suddenly mapping to a second MAC** — the IP↔MAC binding changes (often with a flood of unsolicited "is-at" replies). That duplicate binding is the signature.

</details>

## Mid (apply + analyse — scenario based)

1. You run `arpspoof` to MITM a victim but forget to enable IP forwarding on your attacker box. What does the victim experience, and why does that make the attack "loud"?
2. A junior says "we use VLANs, so the finance segment is secure." Give two reasons that's incomplete.
3. You poisoned the victim, but its traffic to the gateway still isn't reaching you. List three things to check.

<details><summary>Show Mid answers</summary>

1. With forwarding **off**, the victim's intercepted packets hit the attacker and are **dropped** (not relayed), so the victim **loses connectivity** — pages hang, connections die. That's "loud": a sudden outage is exactly what a user reports and a monitor alerts on, so a silent MITM *requires* `ip_forward=1` so the victim notices nothing while you read the relayed traffic.
2. (a) VLANs are a **traffic-separation** feature, not an authenticated boundary — **VLAN hopping** (switch-spoofing, double-tagging) can cross them if the switch is misconfigured (e.g. an access port left able to negotiate a trunk, or a native-VLAN mismatch). (b) VLANs don't stop attacks **within** a segment — an attacker already on the finance VLAN can still ARP-spoof everyone on it. Segmentation shrinks blast radius; it isn't a substitute for DAI/DHCP snooping/802.1X and encryption.
3. (a) **IP forwarding** must be on (`/proc/sys/net/ipv4/ip_forward = 1`). (b) You must poison **both directions** (victim→gateway *and* gateway→victim), or return traffic won't route through you. (c) All hosts must be on the **same host-only segment / interface** (`eth1`, same `192.168.56.0/24`), and no **static ARP** entry is pinning the mapping on either side.

</details>

## Advanced (design + evaluate — architect level)

1. Map each L2 attack (ARP spoof, rogue DHCP, DHCP starvation, MAC flooding) to the switch control that stops it, and explain *why* DHCP snooping must be configured **before** DAI can work.
2. ARP spoofing lets an attacker MITM traffic, but if everything is TLS/SSH they still can't read the content. So is ARP spoofing a solved problem in an all-encrypted network? Argue both sides.
3. You're designing the network for a new office. Describe a defence-in-depth Layer-2 posture and where host-side detection fits relative to the switch controls.

<details><summary>Show Advanced answers</summary>

1. **ARP spoofing → Dynamic ARP Inspection (DAI).** **Rogue DHCP → DHCP snooping.** **DHCP starvation → port security** (cap MACs per port) with DHCP snooping rate-limits. **MAC flooding → port security** (limit/sticky MACs). DAI depends on DHCP snooping because **DAI validates ARP against the snooping binding table** — the IP↔MAC↔port map that DHCP snooping builds as hosts get leases. Without that trusted table, DAI has nothing to check ARP replies against, so snooping is the prerequisite that gives DAI its source of truth. (Static entries cover statically-addressed hosts.)
2. **Solved-ish:** with TLS/SSH everywhere, a MITM sees only ciphertext + metadata; without a trusted cert the attacker can't transparently decrypt (and HSTS/cert-pinning make downgrade/strip attacks fail loudly). **Not solved:** ARP spoofing is still a **DoS** (drop/alter traffic), still enables **downgrade** attempts and captive-portal-style redirection, still exposes **metadata** (who talks to whom, volume, timing), can feed **credential phishing** (redirect to a look-alike), and plenty of internal traffic (legacy, management, IoT) is *not* encrypted. Verdict: encryption removes the *content* prize but not the *disruption, metadata, and downgrade* value — so you still deploy DAI/snooping. Defence in depth: encrypt **and** harden Layer 2.
3. **Posture:** 802.1X on every access port (authenticate the device first); DHCP snooping + DAI on all access VLANs (kill rogue DHCP and ARP spoof); port security / sticky-MAC with sensible limits (kill flooding/starvation); disable auto-trunk negotiation and set a dedicated unused native VLAN (kill VLAN hopping); segment by function with inter-VLAN traffic through a filtering L3 boundary (shrink blast radius); encrypt management and user traffic. **Host-side detection** (`arp_monitor`/arpwatch → SIEM) is the **safety net for what the switch controls miss or can't see** — unmanaged switches, misconfig, gear you don't control, and giving the SOC visibility/alerting even where DAI silently drops the attack. Switch controls *prevent*; host detection *notices and records*. You want both.

</details>
