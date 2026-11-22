# Week 15 · DNS & protocol security — Questions

Answer from memory first, writing under each question. Then expand the key under each level.

## Basic (recall + understanding)

1. On what three things does a classic DNS client accept a response as valid? Why does that make on-path spoofing easy?
2. DNSSEC and DoH both "secure DNS" — what *different* goal does each achieve?
3. Why is an SNMP `community` string of `public` a security problem, not just a default to tidy up?

<details><summary>Show Basic answers</summary>

1. The response must arrive on the right **UDP port**, with the matching **transaction ID**, and the matching **question**. Nothing authenticates the *source*, so an on-path attacker who can already see the query (post-MITM) just copies the ID and question into a forged answer and sends it first — acceptance is guaranteed.
2. **DNSSEC** cryptographically **signs** records, proving the answer is **authentic and unmodified** (integrity/authenticity) — it stops spoofing/poisoning but does **not** hide the query. **DoH/DoT** **encrypt** the query between client and resolver, giving **confidentiality** (and integrity) on the wire — an on-path attacker can't read or forge it, but the record itself isn't signed. One proves the answer; the other hides the conversation.
3. SNMP v1/v2c send the community string **in cleartext**, and it's effectively a password that reads (`public`) or writes (`private`) the device's entire MIB. Anyone who **sniffs** it (Week 13) or guesses a default reads the device's config/inventory — and a sniffed write community lets them *change* it. So `public` isn't untidy; it's an exposed credential granting read access to the network's blueprint.

</details>

## Mid (apply + analyse — scenario based)

1. You spoof `bank.example.com → your IP` and the victim's browser still refuses to show the "bank" site with a security warning. What stopped the attack, and what does that tell you about where DNS sits in the trust chain?
2. Your `dns_monitor.py` flags one name resolving to two different IPs in a capture. Give the benign explanation and the malicious one, and how you'd tell them apart.
3. A team enables DoH on all employee laptops "for security." The security team objects. Give the strongest argument on each side.

<details><summary>Show Mid answers</summary>

1. **TLS certificate validation** stopped it: the attacker's server can't present a valid certificate for `bank.example.com` signed by a trusted CA, so the browser warns/blocks. It tells you DNS is a **trust anchor but not the last line** — DNS spoofing gets the victim to your *IP*, but TLS (PKI, Week 5) independently authenticates the *server*, so a correct HTTPS setup (plus HSTS/pinning) turns a DNS spoof into a visible failure rather than a silent compromise. Defence in depth: spoofing DNS isn't enough if TLS is enforced.
2. **Benign:** many real services (CDNs, load-balanced sites) legitimately return **multiple/rotating IPs**, and caches/geo-DNS vary answers. **Malicious:** a forged answer injected alongside the real one (poisoning). **Tell them apart:** benign multi-IP answers come in the **same response** from your **expected resolver** and are usually in the same netblock/ASN; a spoof shows a **second responder** or an **extra/duplicate** answer, an IP in an unrelated range (e.g. an internal `192.168.x` for a public site), conflicting TTLs, or a race (two responses to one query). Context — resolver identity, ASN, timing — disambiguates; hence `--resolver` in the monitor.
3. **For DoH:** it encrypts queries so on-path parties (rogue Wi-Fi, ISP, an attacker post-MITM) can't read or tamper with users' lookups — real privacy and integrity, especially off the corporate network. **Against (security team):** DoH **bypasses the enterprise's own DNS**, which is a key control and telemetry source — DNS-based malware blocking, data-exfil-over-DNS detection, and content filtering all rely on seeing/resolving internally; DoH to an external resolver blinds them and malware abuses DoH for stealthy C2. Resolution: enterprises run their **own** DoH/DoT resolver and force clients to it (encrypted *and* visible internally), rather than allowing arbitrary external DoH.

</details>

## Advanced (design + evaluate — architect level)

1. You're hardening the management plane of a network you operate (your NMS background). Lay out the target state for SNMP/NETCONF access and justify each control against a specific threat.
2. DNSSEC has existed for two decades but adoption is partial. Give two reasons it's hard, and whether DoT/DoH make it less necessary.
3. Design DNS-based *detection* for a SOC. What are the three highest-value things to watch in DNS telemetry, and why is DNS such rich security data?

<details><summary>Show Advanced answers</summary>

1. **Target state:** (a) **Disable SNMPv1/2c** everywhere; where SNMP is still needed, **SNMPv3 authPriv** only — defeats cleartext-credential sniffing and MIB disclosure. (b) **Manage via NETCONF/RESTCONF over SSH/TLS**, authenticated and **NACM-gated** (least privilege per user/role, Week 8) — so even an authorised session can't exceed its scope. (c) Put all management on an **out-of-band network or a dedicated management VLAN** with **ACLs** permitting only the NMS/jump hosts — defeats reachability from user/compromised segments (the Week 14 foothold). (d) **Centralised auth** (TACACS+/RADIUS) + logging of every config change to the SIEM — accountability and detection. (e) No write-SNMP; config changes only through the audited NETCONF path. Each control maps to a threat: sniffing → encryption; over-privilege → NACM; lateral reach → segmentation; repudiation → central logging.
2. **Hard because:** (a) **operational fragility** — signing zones, key rollover (KSK/ZSK) and chain-of-trust mistakes cause outages, so operators are cautious; (b) **incomplete chain** — it only helps if the zone is signed *and* the resolver validates, and large parts of the tree aren't signed, so the end-to-end guarantee is patchy; plus registrar/DS-record friction. **Do DoT/DoH replace it?** No — they secure the **client↔resolver** hop (confidentiality + integrity *there*), but the resolver↔authoritative path and the answer's **origin authenticity** are DNSSEC's job. A DoH resolver can still be fed a poisoned answer upstream; DNSSEC validation at the resolver is what catches that. They're complementary layers, not substitutes.
3. **Highest-value watches:** (a) **DNS to unapproved resolvers / DoH endpoints** — policy evasion and C2; (b) **high-entropy or algorithmically-generated domain names (DGA)** and **long/odd TXT or subdomain queries** — malware C2 and **DNS tunneling/exfiltration**; (c) **beaconing** — regular-interval lookups of the same domain (C2 heartbeat), and **newly-registered / rare domains**. DNS is rich because **almost every action starts with a lookup**, it's **low-volume and structured** (cheap to log and baseline), and it's **hard for malware to avoid** — so DNS logs catch things that encrypted payloads hide. It's the single most cost-effective telemetry a SOC has, which is exactly why Level 3's detections lean on it.

</details>
