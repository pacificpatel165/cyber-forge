# Week 17 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. A VPN mainly provides...**

- A) a protected tunnel across an untrusted network
- B) antivirus
- C) faster internet

**2. Which key may you send to the other side?**

- A) Private key
- B) Public key
- C) Both

**3. WireGuard runs over...**

- A) TCP
- B) UDP
- C) ICMP

**4. On the outer network, an observer of a WireGuard tunnel sees...**

- A) the web page
- B) the two endpoint addresses, ports and sizes
- C) the private key

**5. ESP in IPsec is...**

- A) the data protection protocol
- B) a key type
- C) a firewall

**Say it aloud**

6. What does a VPN not hide?
7. Public against private key?
8. WireGuard or IPsec: which has less to configure?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | It protects the path between the ends. | 4.1 |
| 2 | **B** | The private key never leaves its machine. | 4.1 |
| 3 | **B** | Commonly port 51820. | 4.1 |
| 4 | **B** | Content is hidden, but the fact of talking is not. | 2.4 |
| 5 | **A** | Encapsulating Security Payload carries the encrypted data. | 4.1 |

6. That two addresses are talking, when, and how much.
7. The public key is shared so others can address you securely; the private key proves you are you.
8. WireGuard: keys, endpoint and allowed IPs.

</details>

## 🟦 Medium

**1. AllowedIPs in WireGuard does...**

- A) only logging
- B) routing out and filtering in for that peer
- C) encryption strength

**2. The negotiation part of IPsec is...**

- A) IKE
- B) ARP
- C) DNS

**3. Tunnel mode, compared with transport mode...**

- A) wraps the whole original packet
- B) encrypts nothing
- C) needs no keys

**4. A peer behind NAT stops receiving after idle time. A common fix is...**

- A) persistent keepalive
- B) bigger keys
- C) disabling encryption

**5. Small pings work through the tunnel but large transfers hang. First suspect?**

- A) MTU
- B) DNS
- C) The public key

**Say it aloud**

6. Why is there no algorithm menu in WireGuard?
7. When would you still choose IPsec?
8. How do you debug a silent tunnel?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | Cryptokey routing. | 4.1 |
| 2 | **A** | Internet Key Exchange agrees keys and algorithms. | 4.1 |
| 3 | **A** | A new outer IP header is added. | 4.1 |
| 4 | **A** | Small regular packets keep the mapping open. | 4.1 |
| 5 | **A** | Wrapping reduces the room for data. | 4.8 |

6. It fixes one modern set, so there is nothing to downgrade or mismatch.
7. Between different vendors' gateways, or where standards and certificates are required.
8. Check the handshake time, then endpoint and port through firewalls, then keys, then allowed IPs and routes.

</details>

## 🟪 Advanced

**1. A VPN user's laptop has malware. The tunnel...**

- A) blocks it
- B) carries its traffic into your network, encrypted
- C) deletes it

**2. A split tunnel means...**

- A) only chosen destinations use the VPN
- B) two VPNs at once
- C) half the encryption

**3. A device with a VPN key is lost. Best action?**

- A) Remove its public key from every peer that trusts it
- B) Wait
- C) Change the port

**4. Why are hand-typed IPsec keys unfit for production?**

- A) No automatic rekeying or identity proof
- B) They are too long
- C) They need UDP

**5. Which log helps investigate VPN misuse?**

- A) Handshake and connection records with source address and time
- B) Screen brightness
- C) Disk temperature

**Say it aloud**

6. Design remote access for 50 staff.
7. VPN against zero trust access?
8. Where does this meet your network management experience?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | The ends are not protected by the tunnel. | 2.4 |
| 2 | **A** | Other traffic goes directly and unseen by you. | 4.1 |
| 3 | **A** | That ends its access. | 4.1 |
| 4 | **A** | IKE provides both. | 4.1 |
| 5 | **A** | Who connected, from where, and when. | 4.4 |

6. One identity per person with multi-factor sign-in, one key per device, narrow access, firewall behind the tunnel, logs, fast removal.
7. A VPN often puts a user on a network. Zero Trust Network Access grants one application after checking identity and device.
8. Management traffic to devices can ride a tunnel on top of its own protection, keeping the management plane private.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
