# Week 15 · DNS & protocol security — Deep dive

> Optional but recommended. One layer below the lab: the entropy that (barely) protects DNS, the crypto that fixes it, and the AI/ML angle.

## The mechanism underneath

![The management plane: cleartext SNMP vs SNMPv3 / NETCONF](img/mgmt-plane-security.svg)

**The thin entropy that "protects" DNS.** A classic DNS response is accepted on three matches: destination port, 16-bit **transaction ID**, and the question. Off-path, that's the attacker's puzzle: guess a **16-bit ID (65,536 values)** before the real answer arrives. The 2008 **Kaminsky attack** made this practical by forcing *many* lookups (random subdomains) so each gave a fresh race, and by poisoning the *resolver's cache* (one hit serves everyone). The fix wasn't new crypto — it was **source-port randomisation**, adding ~16 bits so the attacker must match port **and** ID (~2^32), turning seconds into infeasible. That's the whole reason DNS limped on without authentication for decades — and why, **on-path** (where you *see* the ID and port), there's no entropy to beat at all, so the lab spoof is trivial.

**DNSSEC's chain of trust.** DNSSEC signs each record set with an **RRSIG**, verifiable with the zone's **ZSK**, which is signed by its **KSK**, whose fingerprint (**DS record**) sits in the parent zone, up to the **root KSK** — a public trust anchor baked into resolvers. A validating resolver walks that chain and sets the **`ad`** (authenticated data) flag only if every link verifies. It proves **origin authenticity and integrity** — but the records are still **public and readable**, which is precisely why DNSSEC and DoT/DoH are *different* tools: signatures vs secrecy.

**DoT vs DoH, concretely.** **DoT** runs DNS inside TLS on a **dedicated port 853** — easy for an enterprise to see "that's encrypted DNS" and allow/deny as policy. **DoH** runs it inside normal **HTTPS on 443**, indistinguishable from web traffic — maximal privacy, but it **blends into the noise**, which is why it's contentious: it bypasses network DNS controls and malware uses it for stealthy C2. Same crypto, very different operational visibility.

**Why SNMP v2c leaks and v3 doesn't.** SNMP encodes messages in **ASN.1 BER**; in v1/v2c the **community string is just another field in the clear** — you extracted `public` from one packet with `tshark -e snmp.community`. **SNMPv3's USM** replaces it: each message is bound to a user and an **engineID**, **authenticated** with an HMAC (SHA) over the message, and, at **`authPriv`**, the varbind payload is **encrypted** (AES). The three levels — `noAuthNoPriv`, `authNoPriv`, `authPriv` — are a dial from "named but open" to "authenticated and confidential." Your verified capture showed the difference: v2c exposed `Server Room A` and `public`; v3 `authPriv` exposed neither.

**NETCONF/RESTCONF — secure by construction.** NETCONF is an SSH **subsystem** on port **830**: you authenticate to SSH first (keys/user), then exchange YANG-modelled config inside that encrypted channel, with **NACM** (Week 8) enforcing per-user read/write/exec rules on specific data paths. RESTCONF is the same model over HTTPS. There's no cleartext-credential mode to misconfigure — which is the structural reason it's the management plane to standardise on, and SNMPv1/2c the one to retire.

## Trade-offs an architect must weigh

- **DNSSEC: integrity vs operational risk.** Signing and key rollover add failure modes (an expired signature = an outage); it only helps where zones are signed *and* resolvers validate, so the chain is patchy. Worth it for high-value zones; not free.
- **DoH: privacy vs enterprise control.** Great for users on hostile networks; blinds the enterprise's DNS-based detection and filtering. The resolution is running your *own* DoH/DoT resolver and forcing clients to it — encrypted *and* visible internally.
- **SNMPv3/NETCONF: security vs inertia.** v2c is everywhere and trivial to stand up; v3 needs user/key management and NETCONF needs tooling. The migration cost is real, which is exactly why insecure management lingers — and why "retire v2c" is an architecture decision, not a checkbox.
- **Out-of-band management: safety vs cost.** A separate management network is the strongest control and the most expensive; a locked-down management VLAN with ACLs is the common compromise.

## Further reading

- [RFC 4033 — DNSSEC introduction & requirements](https://www.rfc-editor.org/rfc/rfc4033)
- [RFC 7858 (DoT) and RFC 8484 (DoH)](https://www.rfc-editor.org/rfc/rfc7858)
- [RFC 3414 — SNMPv3 User-based Security Model (USM)](https://www.rfc-editor.org/rfc/rfc3414)
- [MITRE ATT&CK — DNS Spoofing / Adversary-in-the-Middle (T1557) & Application Layer Protocol: DNS (T1071.004)](https://attack.mitre.org/techniques/T1071/004/)

## AI/ML angle

**DNS is the single richest, cheapest security telemetry — and it's an ML playground.** Almost every action begins with a lookup, the data is small and structured, and malware struggles to avoid it, so three detections pay off hugely: **(1) DGA detection** — malware generates algorithmic domains (`kq3v9z7x1p.com`); a character-level model (n-gram entropy, or a small classifier/LSTM) separates these from human-memorable names cheaply and at scale. **(2) DNS tunneling/exfiltration** — data smuggled in query names/TXT answers shows as **abnormal query length, high entropy, and volume per parent domain**; simple features catch most of it. **(3) Beaconing** — periodic lookups of one domain (C2 heartbeat), the same periodicity analysis you'd use on flows (Week 13). These extend your Weeks 12–14 anomaly habit up to the name layer; keep DNS logs as labelled training data alongside flows.

**The management plane is ML-able too — on telemetry you've shipped.** SNMP/NETCONF access patterns (a get from a *new* source IP, a config-change burst, an off-hours write) are exactly the SNMP/NETCONF telemetry you collected at scale, now scored for anomalies — "ML for management-plane security" is, for you, feature engineering on familiar data.

**AI-augmented SOC — and a sharp guardrail here.** An LLM is excellent at triaging DNS logs: "is `kq3v9z7x1p.com` a DGA?", clustering rare domains, summarising a tunneling pattern, drafting the block list. **But a domain name is attacker-controlled input**, so the OWASP-LLM boundary is especially concrete this week: the triage agent **summarises and scores, it never resolves or acts** on a domain it was handed — never fetch it, never push a firewall block on its own say-so — because a crafted name (or a TXT record the malware author wrote) is precisely the injection an over-trusted agent would execute. Read-only enrichment on logs you already have; a human authorises the block. Same boundary as Weeks 12–14, and here the untrusted input is literally a string the adversary chose.
