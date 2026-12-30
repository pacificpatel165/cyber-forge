# Week 15 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. DNS turns...**

- A) names into addresses
- B) addresses into MACs
- C) ports into users

**2. Classic DNS is...**

- A) encrypted
- B) cleartext, usually UDP port 53
- C) only on port 443

**3. In SNMPv2c the password-like value is the...**

- A) community string
- B) object ID
- C) TTL

**4. Which SNMP level both authenticates and encrypts?**

- A) noAuthNoPriv
- B) authNoPriv
- C) authPriv

**5. NETCONF normally runs over...**

- A) SSH, port 830
- B) Telnet, port 23
- C) UDP, port 161

**Say it aloud**

6. What is a community string?
7. Why is DNS trusted too much?
8. Name a safer management protocol.

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | It is the internet's phone book. | 2.4 |
| 2 | **B** | Anyone on the path can read it. | 2.4 |
| 3 | **A** | It travels readable. | 2.4 |
| 4 | **C** | Auth proves identity, Priv encrypts. | 4.1 |
| 5 | **A** | It is encrypted and authenticated by design. | 4.1 |

6. A shared word that SNMP versions 1 and 2c use as a password, sent in cleartext.
7. A matching answer is accepted without proof of who sent it.
8. NETCONF over SSH or RESTCONF over HTTPS.

</details>

## 🟦 Medium

**1. A forged DNS answer wins when it matches and...**

- A) arrives first
- B) is bigger
- C) uses TCP

**2. DNSSEC gives...**

- A) privacy
- B) proof the record is genuine
- C) faster lookups

**3. DNS over TLS gives...**

- A) encryption to the resolver
- B) signed records
- C) a new name

**4. 'rocommunity public 127.0.0.1' and a walk from Kali gives...**

- A) full data
- B) a timeout
- C) an encrypted reply

**5. One name resolves to two addresses in one capture. You should...**

- A) call it an attack at once
- B) check for load balancing or a CDN, then the source and timing
- C) ignore DNS

**Say it aloud**

6. DNSSEC against DNS over TLS?
7. Why did the lab's snmpwalk from Kali fail as first written?
8. How do you spot poisoning?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | The later real answer is ignored. | 2.4 |
| 2 | **B** | Signatures, not encryption. | 4.1 |
| 3 | **A** | It protects that hop. | 4.1 |
| 4 | **B** | Only the local machine is allowed. | 4.1 |
| 5 | **B** | Many real services have several addresses. | 4.4 |

6. DNSSEC proves the record. DNS over TLS hides and protects the trip.
7. The community line allowed only 127.0.0.1.
8. Conflicting answers for one name, or answers from a source that is not your resolver.

</details>

## 🟪 Advanced

**1. A company deploys DNS over HTTPS in browsers. A side effect is...**

- A) DNS filtering and logging can be bypassed
- B) SNMP stops
- C) ARP is encrypted

**2. Your resolver validates DNSSEC but the name is not signed. Result?**

- A) It is protected
- B) No DNSSEC protection for that name
- C) It cannot be resolved

**3. v2c cannot be removed yet. Best interim step?**

- A) Longer community word only
- B) Read-only, restricted to manager addresses, on a separate network
- C) Open it to all so it is simple

**4. A useful SNMP alert is...**

- A) requests from an address that is not a known manager
- B) any packet at all
- C) every successful poll

**5. Which evidence shows a resolver was poisoned?**

- A) Its cache holds an address the authoritative server does not give
- B) A slow ping
- C) A full disk

**Say it aloud**

6. Plan the move from SNMPv2c to secure management.
7. Where do out-of-band networks help?
8. What did your NETCONF work give you here?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Lookups hide inside normal web traffic. | 4.4 |
| 2 | **B** | Signing must be done by the domain owner. | 4.1 |
| 3 | **B** | Limit who can reach it and what it can do. | 4.1 |
| 4 | **A** | Managers are a short, known list. | 4.4 |
| 5 | **A** | Compare with the source of truth. | 4.8 |

6. List the pollers, add v3 users beside v2c, move each poller, restrict then remove v2c, alert on leftovers.
7. Even a weak protocol is unreachable from user segments.
8. Models, sessions and access control: the parts that make management secure by design.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
