# Week 15 · DNS & protocol security — Theory

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. The forged DNS answer wins the race**

![The forged DNS answer wins the race](img/scene-1.gif)

**🎬 2. Sealing the question: DoT and DNSSEC**

![Sealing the question: DoT and DNSSEC](img/scene-2.gif)

**🎬 3. SNMP v2c against v3**

![SNMP v2c against v3](img/scene-3.gif)

> Time: ~45 min. Read once, skim the summary, then open `02-lab.md` and poison a name on your own lab.

DNS is the internet's phone book — and like Layer 2 (Week 14), it was built for a trusted network, so by default it **believes whatever answer comes back first**. This week you poison it, then encrypt it; then you turn to the **management plane** — SNMP and NETCONF, your home turf — and see why `community = public` is a security incident and what replaces it.

![DNS resolution, and where an on-path spoof injects a lie](img/dns-resolution-spoof.svg)

---

## Abbreviations (quick reference)

| Short | Full name |
| --- | --- |
| **DNS** | Domain Name System — maps names to IPs (mostly UDP/53) |
| **A / AAAA / CNAME / MX / TXT / NS** | DNS record types: IPv4 / IPv6 / alias / mail / text / nameserver |
| **TTL** | Time To Live — how long a DNS answer may be cached |
| **TLD** | Top-Level Domain (`.com`, `.org`) |
| **resolver** | the recursive server that does the lookup for you (`/etc/resolv.conf`) |
| **DNSSEC** | DNS Security Extensions — cryptographically *signs* records (authenticity, **not** privacy) |
| **DoT / DoH** | DNS over TLS (port 853) / DNS over HTTPS (port 443) — *encrypt* the query |
| **SNMP** | Simple Network Management Protocol (UDP/161) |
| **MIB / OID** | Management Information Base / Object Identifier — the data tree SNMP reads |
| **community string** | SNMP v1/v2c's cleartext "password" (e.g. `public`, `private`) |
| **USM** | User-based Security Model — SNMPv3's per-user auth + encryption |
| **NETCONF / RESTCONF** | network-config protocols over SSH (830) / HTTPS, driven by **YANG** models |
| **NACM** | NETCONF Access Control Model (Week 8) |
| **OOB** | Out-Of-Band — a separate management network |

---

## Why this matters

**DNS is a trust anchor:** poison one answer and you redirect *everything* that name touches — a victim typing `bank.example.com` lands on your server, every TLS session starts by trusting the IP DNS handed over, software updates fetch from wherever DNS points. And **the management plane is the keys to the kingdom:** SNMP and NETCONF read and *change* device configuration at scale. An attacker who sniffs a `public` community string or an SNMPv1 session has read the network's blueprint; one who reaches a writable SNMP/NETCONF interface can reconfigure it. These are the two highest-leverage protocols on a network, and both have insecure legacy modes that are still everywhere.

---

## Core concepts

**How DNS resolves.** Your host (the **stub resolver**) asks a configured **recursive resolver** for a name. If it's not cached, the resolver walks the tree: a **root** server points it to the **TLD** server (`.com`), which points to the domain's **authoritative** server, which returns the **A record**. The answer is cached for its **TTL**. Classic DNS is **UDP/53, cleartext, and unauthenticated** — a response is accepted if it arrives on the right port with the matching **transaction ID** and question.

**DNS spoofing / cache poisoning.** Because acceptance is just "right port + right ID + right question", an attacker who can **answer faster than the real server** wins. Two flavours:
- **On-path (easy, in your lab):** after an ARP MITM (Week 14), you *see* the victim's query and simply reply with a forged answer — `bank.example.com → your IP`. No guessing needed.
- **Off-path (the Kaminsky attack):** a remote attacker floods forged answers, racing to guess the 16-bit transaction ID (and, pre-2008, a predictable source port) before the real reply lands; a hit **poisons the resolver's cache** so *every* client gets the lie until the TTL expires. (Source-port randomisation made this much harder, which is why it's a 2008 story — but it's why the entropy matters.)

**Securing DNS — three tools, two different goals.**
- **DNSSEC** cryptographically **signs** records (RRSIG) with a chain of trust from the root. It proves an answer is **authentic and unmodified** — it defeats spoofing/poisoning. It does **not** encrypt: anyone can still *see* your queries.
- **DoT (DNS over TLS, 853)** and **DoH (DNS over HTTPS, 443)** **encrypt** the query between you and the resolver — they give **confidentiality and integrity on the wire**, so an on-path attacker can't read or forge it. DoH hides inside normal HTTPS (443), which is great for privacy and controversial for enterprises (it bypasses their DNS-based filtering/visibility).
- They're complementary: DNSSEC proves the *answer* is genuine; DoT/DoH hides the *conversation*. Defence in depth uses both.

**The management plane — SNMP and NETCONF.** This is where your experience is the lesson:
- **SNMP v1 / v2c** authenticate with a **community string** sent **in cleartext**. `public` (read) and `private` (write) are the defaults, widely left unchanged. Anyone who sniffs one (Week 13) or guesses it can **read the entire MIB** — device model, config, interfaces, routes, often more — and with the write community, *change* it. This is a protocol with a password taped to the outside.
- **SNMPv3** replaces that with the **User-based Security Model**: per-user **authentication** (SHA) *and* **encryption/privacy** (AES) — `authPriv`. Same data, now authenticated and confidential.
- **NETCONF/RESTCONF** were designed secure: NETCONF runs **over SSH (port 830)**, RESTCONF **over HTTPS**, both authenticated and encrypted, both driven by **YANG** models and gated by **NACM** (Week 8). They're the modern management plane you built at scale — and the reason to retire SNMPv1/2c.

**The common thread (again):** DNS and SNMPv1/2c trust the network. The fixes add the missing **authentication** (DNSSEC, SNMPv3/NETCONF) and **encryption** (DoT/DoH, SNMPv3, SSH/TLS), plus **segmentation** (out-of-band management, ACLs) so the plane isn't reachable by untrusted parties in the first place.

---

## Networking / telecom analogy

This is the week you could teach. You've run **SNMP and NETCONF/RESTCONF in production at scale** — you've *seen* `community public`, debugged NETCONF-over-SSH, and built NMS plugins driving YANG. What Level 2 adds is the **attacker's view of the gear you operated**: that the cleartext community you configured is a credential an eavesdropper reads off the wire in one packet; that an SNMPv1 trap or get-response is an information-disclosure feed; that a management plane reachable from a user VLAN is a single sniff away from compromise. The defences are things you already know how to deploy — **SNMPv3 authPriv, NETCONF/RESTCONF over SSH/TLS, NACM, management ACLs, out-of-band networks** — reframed from "network hygiene" to "security controls with a threat model." DNS is the same story one layer up: a lookup service you've relied on, now seen as a spoofable trust anchor.

---

## Key terms

| Term | Meaning |
| --- | --- |
| **cache poisoning** | injecting a forged answer so a resolver caches (and serves) a lie |
| **on-path spoof** | forging DNS after you can see the query (post-MITM) |
| **Kaminsky attack** | off-path poisoning by racing/guessing the transaction ID |
| **DNSSEC** | signs records for authenticity/integrity (not confidentiality) |
| **DoT / DoH** | encrypt DNS over TLS (853) / HTTPS (443) for confidentiality |
| **community string** | SNMP v1/v2c cleartext credential (`public`/`private`) |
| **SNMPv3 authPriv** | per-user authentication + encryption (SHA + AES) |
| **NETCONF/RESTCONF** | secure config protocols over SSH/HTTPS, YANG-modelled, NACM-gated |
| **out-of-band (OOB)** | a separate management network, unreachable from user segments |

---

## Summary (5 bullets)

- **DNS believes the first matching answer:** right port + transaction ID + question = accepted, so whoever answers fastest wins — trivially, once you're on-path (Week 14).
- **Two fixes, two goals:** **DNSSEC** *signs* answers (authenticity, stops poisoning); **DoT/DoH** *encrypt* queries (confidentiality, stops on-path read/forge). Use both.
- **SNMP v1/v2c is a cleartext password:** the `public`/`private` community is sniffable and reads/writes the whole MIB — treat it as an exposure.
- **SNMPv3 (authPriv) and NETCONF/RESTCONF (over SSH/TLS, NACM) are the secure management plane** — the modern gear you've operated, now understood as the control.
- **Segment the management plane:** out-of-band networks and ACLs keep these high-value protocols unreachable from untrusted segments — authentication and encryption *and* isolation.
