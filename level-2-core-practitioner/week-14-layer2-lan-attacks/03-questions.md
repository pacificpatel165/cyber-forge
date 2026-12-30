# Week 14 · Questions

> [!TIP]
> **Instant answers and a score:** open [`visual-lesson.html`](visual-lesson.html) in a browser or with VS Code **Live Preview**.

🟩 Basic → 🟦 Medium → 🟪 Advanced. Choose first, then open the key under that level.

## 🟩 Basic

**1. ARP turns...**

- A) a name into an IP address
- B) an IP address into a MAC address
- C) a port into a program

**2. Why is ARP easy to fool?**

- A) It is encrypted badly
- B) Replies are not authenticated
- C) It uses port 21

**3. Which command shows the neighbour table on Linux?**

- A) ip neigh
- B) ip route
- C) ss -l

**4. A man-in-the-middle...**

- A) sits between two parties and relays traffic
- B) only scans ports
- C) deletes files

**5. DHCP gives a new device...**

- A) a MAC address
- B) an IP address and network settings
- C) a password

**Say it aloud**

6. Explain ARP spoofing in two sentences.
7. Why does the victim not notice?
8. Which layer is attacked?

<details><summary>🟩 Show Basic answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **B** | It works only inside the local network. | 2.4 |
| 2 | **B** | A host accepts a claim without proof. | 2.4 |
| 3 | **A** | Route is for paths, ss is for sockets. | 4.8 |
| 4 | **A** | Both sides think they talk to each other. | 2.4 |
| 5 | **B** | Address, mask, gateway and DNS server. | 2.4 |

6. A device claims another device's address. Others believe it and send their traffic to the liar.
7. Kali forwards the packets, so the service still works.
8. Layer 2, the local link.

</details>

## 🟦 Medium

**1. Why turn on forwarding in a man-in-the-middle?**

- A) So the victim stays online and notices nothing
- B) To encrypt packets
- C) To scan faster

**2. You spoof victim and gateway. The victim talks to a server on the same network. Do you see it?**

- A) Yes, all traffic
- B) No, it goes directly
- C) Only the passwords

**3. One IP address suddenly has a second MAC. This is...**

- A) a strong sign of ARP spoofing
- B) normal DNS behaviour
- C) a full disk

**4. DHCP starvation causes...**

- A) no addresses left for real devices
- B) faster Wi-Fi
- C) encrypted leases

**5. nud permanent means...**

- A) the entry expires fast
- B) ARP replies cannot change it
- C) the host is offline

**Say it aloud**

6. Why lie in both directions?
7. Why was spoofing the gateway not enough for the FTP login?
8. How would you spot it from the victim?

<details><summary>🟦 Show Medium answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | Without it, the traffic stops at the attacker. | 2.4 |
| 2 | **B** | Local traffic does not use the gateway. | 2.4 |
| 3 | **A** | Check for a hardware swap or failover pair before you act. | 4.4 |
| 4 | **A** | It is a denial of service. | 2.4 |
| 5 | **B** | It is pinned until you delete it. | 4.1 |

6. To see requests and replies.
7. The server is on the same network, so the packets never go to the gateway.
8. Two addresses share one MAC in the neighbour table, or a known MAC changes.

</details>

## 🟪 Advanced

**1. Dynamic ARP Inspection needs a trusted list. It usually comes from...**

- A) DHCP snooping
- B) the DNS cache
- C) the routing table

**2. Does HTTPS or SSH stop ARP spoofing?**

- A) Yes, the spoof fails
- B) No, but the attacker cannot read the content
- C) Only on Wi-Fi

**3. A VLAN (Virtual LAN) alone...**

- A) authenticates devices
- B) shrinks who can be attacked, but is not authentication
- C) encrypts traffic

**4. You do not control the switch. Best detection?**

- A) Watch IP to MAC changes on hosts or a sensor
- B) Turn off ARP
- C) Block all pings

**5. A router failover moves a shared IP to another MAC and your alarm fires. You should...**

- A) remove the alarm
- B) record known pairs and alert on unknown ones
- C) reboot both routers

**Say it aloud**

6. Order the switch controls you would deploy.
7. What breaks if you enable inspection carelessly?
8. How does your switch card experience help?

<details><summary>🟪 Show Advanced answers</summary>

| | Answer | Why | Security+ SY0-801 |
|---|---|---|---|
| 1 | **A** | The binding table maps IP, MAC, VLAN and port. | 4.1 |
| 2 | **B** | The redirect still happens. Encryption limits the damage. | 4.1 |
| 3 | **B** | It separates segments. | 4.1 |
| 4 | **A** | A monitor like arp_monitor.py or arpwatch. | 4.4 |
| 5 | **B** | Tune the rule instead of losing it. | 4.4 |

6. DHCP snooping first, then Dynamic ARP Inspection which depends on it, with port security; 802.1X to control who connects.
7. Devices with static addresses are not in the binding table and get dropped unless you add them.
8. You know the frame path and the CAM table, so you can specify where each check must sit.

</details>

## 🎯 Security+ (SY0-801) map

| Objective | Topic |
|---|---|
| 2.4 | Vulnerabilities and attack surfaces |
| 4.1 | Hardening and mitigating controls |
| 4.4 | Alerting and monitoring |
| 4.8 | Data sources for investigation |
