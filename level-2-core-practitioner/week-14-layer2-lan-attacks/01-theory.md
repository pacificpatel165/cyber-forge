# Week 14 · Layer-2 & LAN attacks — Theory

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. ARP spoofing, step by step**

![ARP spoofing, step by step](img/scene-1.gif)

**🎬 2. Why the old spoofing pair missed the login**

![Why the old spoofing pair missed the login](img/scene-2.gif)

**🎬 3. A static entry blocks the lie**

![A static entry blocks the lie](img/scene-3.gif)

**🎬 4. DHCP pool starvation (illustration)**

![DHCP pool starvation (illustration)](img/scene-4.gif)

> Time: ~45 min. Read once, skim the summary, then open `02-lab.md` and poison your own lab.

Weeks 12–13 worked at Layer 3+ (IP, ports, services). This week drops to **Layer 2 — the local wire itself**, where the protocols that glue a LAN together (ARP, DHCP) were designed in an era of trusted networks and have **no authentication at all**. That single fact is the whole week: on a LAN, whoever shows up can lie about who they are, and everyone believes them.

![ARP spoofing turns a direct path into a man-in-the-middle](img/arp-spoofing-mitm.svg)

---

## Abbreviations (quick reference)

| Short | Full name |
| --- | --- |
| **MAC** | Media Access Control address — a NIC's Layer-2 hardware address |
| **ARP** | Address Resolution Protocol — maps an IP to a MAC on the LAN |
| **gratuitous ARP** | an unsolicited ARP reply ("is-at") nobody asked for |
| **DHCP** | Dynamic Host Configuration Protocol — hands out IP/gateway/DNS |
| **DORA** | DHCP's four steps: Discover → Offer → Request → Ack |
| **MITM** | Man-in-the-Middle — attacker silently relays (and reads) two parties' traffic |
| **CAM table** | a switch's MAC-address table (which MAC is on which port) |
| **VLAN / 802.1Q** | Virtual LAN / the tag that marks a frame's VLAN |
| **DAI** | Dynamic ARP Inspection — a switch feature that drops forged ARP |
| **DHCP snooping** | a switch feature that only trusts DHCP from approved ports |
| **802.1X** | port-based Network Access Control — authenticate the device before the port opens |
| **NAC** | Network Access Control |

---

## Why this matters

Once an attacker has a foothold on your LAN — a rogue laptop in a meeting room, a compromised IoT device, a container on a flat network — Layer 2 gives them a terrifying amount of leverage *without any credentials*: they can become the **man-in-the-middle** for every other host, read and modify traffic, hand out a poisoned gateway, or knock the network offline. None of it requires breaking a password; it only requires being *on the segment*. This is why "flat networks are dangerous" and why segmentation, which sounds like networking hygiene, is a security control. It's also where your telecom/switching background pays off directly — you've worked *inside* this layer.

---

## Core concepts

**The LAN and the switch.** Hosts on a LAN talk by **MAC address**. A switch learns which MAC lives on which physical port and stores it in its **CAM table**, then forwards each frame only to the right port. To send to an IP, a host must first learn that IP's MAC — and that's ARP's job.

**ARP — and why it's trivially poisoned.** To reach `192.168.56.1`, a host broadcasts *"who has 192.168.56.1?"* and waits for *"192.168.56.1 is-at `aa:bb:…`"*. It caches that mapping. The fatal flaw: **ARP has no authentication and hosts accept unsolicited replies.** So an attacker simply *announces* "the gateway is at MY MAC" — a forged **gratuitous ARP** reply — and the victim's cache now points the gateway's IP at the attacker. Do it in both directions (tell the victim you're the gateway, tell the gateway you're the victim) and you're the **man-in-the-middle**: every packet between them flows through you. Turn on IP forwarding and neither side notices; now you can sniff it (Week 13) — including the cleartext passwords you learned to read.

**DHCP — and its two attacks.** A new host gets its IP via **DORA**: it broadcasts a **Discover**, a DHCP server **Offers** an address, the host **Requests** it, the server **Acks**. DHCP is also unauthenticated, which enables two attacks:
- **DHCP starvation:** flood the server with **Discover**s from thousands of fake MACs until the address **pool is exhausted** — now real hosts can't get an IP (denial of service).
- **Rogue DHCP:** stand up your *own* DHCP server and answer faster; your Offer hands the victim **your** machine as its gateway and DNS — a man-in-the-middle set up at join time, no ARP spoofing needed.

**MAC flooding (bonus).** A switch's CAM table is finite. Flood it with thousands of fake source MACs and it overflows; many switches then **fail open** and flood all frames to every port like a dumb hub — so the attacker sniffs everyone's traffic. (Mitigated by *port security*.)

**VLANs — segmentation, and its limits.** A **VLAN** splits one physical switch into isolated Layer-2 segments (tagged with **802.1Q**). It's a core segmentation tool — but it's a *traffic-separation* feature, not a hardened security boundary. **VLAN hopping** attacks (switch-spoofing by pretending to be a trunk; double-tagging to jump a VLAN) show that a misconfigured switch lets an attacker reach VLANs they shouldn't. VLANs reduce blast radius; they don't by themselves stop a determined L2 attacker.

**The common thread:** every one of these works because the protocol **assumes everyone on the segment is honest.** The defences all add the missing check.

---

## Networking / telecom analogy

This is the most "home turf" week yet — you did **CLI development for Layer-2 switch cards**. You built the plane these attacks target. ARP poisoning abuses the very `is-at` resolution your switches forwarded; DHCP starvation and rogue DHCP abuse the DORA exchange you've debugged; MAC flooding overflows the CAM table you implemented. And the defences are **switch features you'd configure**: **DHCP snooping** (trust DHCP offers only from the uplink port) kills rogue DHCP; **Dynamic ARP Inspection** (drop ARP that disagrees with the DHCP-snooping binding table) kills ARP spoofing; **port security** (limit/sticky MACs per port) kills MAC flooding and starvation; **802.1X** authenticates the device before the port carries any data. You already know this layer as an implementer — this week you see it as an attacker so you can specify those switch controls as a *security architect*, not just a network one.

---

## Key terms

| Term | Meaning |
| --- | --- |
| **ARP spoofing / poisoning** | forged `is-at` replies that redirect an IP's traffic to the attacker |
| **gratuitous ARP** | an unsolicited ARP reply — the poisoning vehicle |
| **man-in-the-middle** | attacker relays two parties' traffic, reading/altering it |
| **DHCP starvation** | exhaust the DHCP pool with fake Discovers (a DoS) |
| **rogue DHCP** | attacker's DHCP server hands out itself as gateway/DNS |
| **MAC flooding** | overflow the switch CAM table so it floods (fail-open) |
| **VLAN hopping** | reach a VLAN you shouldn't (switch-spoof / double-tag) |
| **DAI / DHCP snooping / port security / 802.1X** | the switch controls that add the missing authentication |

---

## Summary (5 bullets)

- **Layer 2 is trust-by-default:** ARP and DHCP have no authentication, so anyone *on the segment* can lie and be believed — no password needed.
- **ARP spoofing = MITM:** forged "the gateway is at my MAC" replies redirect traffic through the attacker, who then sniffs the cleartext (Week 13).
- **DHCP has two attacks:** *starvation* exhausts the pool (DoS); *rogue DHCP* hands victims a poisoned gateway/DNS at join time.
- **VLANs segment but don't fully secure:** they shrink blast radius; VLAN hopping shows a misconfigured switch still leaks.
- **The fixes are switch controls you know:** DHCP snooping, Dynamic ARP Inspection, port security and 802.1X each add the authentication the protocol lacked — plus host-side detection for when you don't own the switch.
