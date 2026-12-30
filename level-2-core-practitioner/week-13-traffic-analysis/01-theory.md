# Week 13 · Traffic analysis — Theory

> 🚪 **Start here:** open [`visual-lesson.html`](visual-lesson.html) in a browser, or in VS Code with Microsoft's **Live Preview**. GitHub shows HTML as source, so use the animations below there. Every command with its flags: [`06-commands.md`](06-commands.md).

**🎬 1. Peel a packet layer by layer**

![Peel a packet layer by layer](img/scene-1.gif)

**🎬 2. Cleartext against encrypted**

![Cleartext against encrypted](img/scene-2.gif)

**🎬 3. The scan shape in the flow log**

![The scan shape in the flow log](img/scene-3.gif)

> Time: ~45 min. Read once, skim the summary, then open `02-lab.md` and watch your own packets.

Last week you *made* traffic — a scan is just packets on a wire. This week you learn to **read** that wire: packet-by-packet with **Wireshark**, and flow-by-flow at scale with **Zeek**. Reading traffic is how a defender turns "something's happening on the network" into "host .10 scanned .20, then logged in over cleartext FTP at 13:41."

![Where sniffing happens, and the two lenses](img/capture-stack.svg)

---

## Abbreviations (quick reference)

| Short | Full name |
| --- | --- |
| **pcap** | packet capture (the saved file format, and the `libpcap` library) |
| **NIC** | Network Interface Card |
| **tshark** | the command-line version of **Wireshark** |
| **BPF** | Berkeley Packet Filter — the *capture* filter language (`tcp port 80`) |
| **Zeek** | a network-security monitor that turns packets into structured **logs** (formerly "Bro") |
| **conn.log** | Zeek's connection log — one line per flow (its flagship output) |
| **NSM** | Network Security Monitoring — watching traffic for security, not debugging |
| **flow** | one connection: a src/dst IP+port pair over time (not a single packet) |
| **SPAN / TAP** | switch port-mirroring / a physical tap — how you get a copy of traffic |
| **promiscuous mode** | a NIC setting to accept frames not addressed to it (to sniff) |
| **TLS / SNI** | Transport Layer Security / Server Name Indication (the hostname, visible even in TLS) |
| **conn_state** | Zeek's per-flow verdict: `SF` normal, `S0` no reply, `REJ` rejected, … |

---

## Why this matters

A scan, a login, an exfiltration — they all cross the network as packets. If you can read them, the network becomes the **highest-fidelity evidence source you have**: it doesn't lie the way a compromised host's own logs might (an attacker who owns a box can edit its logs — Week 9's T1070 — but can't un-send the packets they already put on the wire). Traffic analysis is the backbone of **Network Security Monitoring** and the data that feeds every SIEM, including the Elastic one you'll build in Level 3.

Two jobs, two tools: **Wireshark** is the *microscope* — total detail on one packet or one conversation, perfect for "what exactly happened here?" **Zeek** is the *satellite view* — it watches everything and writes a compact, structured log per connection, perfect for "what's happening across the whole network, and what's abnormal?" You need both: the microscope to understand, the satellite to notice.

---

## Core concepts

**How sniffing works.** A capture tool puts the NIC (or a virtual interface) into **promiscuous mode** and hands every frame to **libpcap**, which copies it to disk as a **pcap** file. On a switched network you only see your own traffic unless you arrange a copy — a **SPAN/mirror port** or a **TAP** (or, on your host-only lab, every VM shares the virtual wire, so you can see it all). `tcpdump` captures; **Wireshark/tshark** capture *and* decode.

**Capture filter vs display filter — a classic trip-up.**
- A **capture filter** (BPF syntax, `tcp port 80`) decides what gets *written to disk* — applied before capture, can't be changed after.
- A **display filter** (Wireshark syntax, `http.request.method == "POST"`) decides what you *see* in an already-captured file — applied after, changeable freely.
Rule of thumb: capture broad (so you don't lose evidence), filter narrow on display.

**The packet view (Wireshark).** Every packet is decoded layer by layer — Ethernet → IP → TCP → the application protocol. You can **Follow a TCP Stream** to reassemble a whole conversation (the HTTP request and response, the FTP commands) into readable text. This is where you *see* a cleartext password, read an HTTP exchange, or watch the `SYN → SYN-ACK → ACK` handshake you learned last week actually happen.

**The flow view (Zeek).** Zeek doesn't make you read packets. It watches the stream and writes **one line per connection** to `conn.log` — who talked to whom, which service, how long, how many bytes, and a **conn_state** verdict. It also splits out protocol logs: `http.log`, `dns.log`, `ssl.log`, `files.log`, `weird.log`, `notice.log`. A full-packet capture of a busy network is gigabytes; Zeek's logs are a tiny, queryable summary of the same thing — which is exactly why they go into a SIEM.

**conn_state — the one-letter story of a flow.** `SF` = normal setup and teardown (a real session). `S0` = a SYN was sent but nothing came back (a probe to a filtered/dead port — the *scan* signature). `REJ` = the connection was rejected with a RST (a probe to a closed port). A page full of `S0`/`REJ` from one source to many ports *is* a port scan, visible in one column.

**Encrypted vs cleartext.** In a **cleartext** protocol (FTP, Telnet, HTTP, SNMPv1/2) the credentials and data are right there in the bytes — Wireshark shows the password. In an **encrypted** one (SSH, TLS/HTTPS) you see the *metadata* — who connected, when, how much data, and (via **SNI**) often the hostname — but not the content. That gap is the whole argument for Level 1's crypto: encryption doesn't hide *that* you talked, it hides *what you said*.

---

## Networking / telecom analogy

This is squarely your world. Wireshark is the **protocol analyzer you've used to debug SIP, RTSP, H.323 and NETCONF** — same tool, new intent: you're not chasing a malformed `INVITE`, you're hunting an attacker's `SYN` sweep and a cleartext login. And Zeek's `conn.log` is **flow records / CDRs for the whole network** — the same summarise-every-session idea behind NetFlow and the call-detail records and NMS telemetry you built dashboards on. You already think in "per-session summary vs full packet trace"; traffic analysis points that instinct at security. One new reflex to add: on the management plane you debugged *your* protocols; here you read *an adversary's* behaviour, where "normal vs abnormal" is the whole question.

---

## Key terms

| Term | Meaning |
| --- | --- |
| **Wireshark / tshark** | packet-level analyser — decode, filter, follow a stream (the microscope) |
| **Zeek** | connection-level monitor — structured logs per flow (the satellite) |
| **capture filter (BPF)** | what gets written to the pcap; set before capture |
| **display filter** | what you see in a captured file; changeable after |
| **Follow TCP Stream** | reassemble a conversation into readable text |
| **conn.log** | Zeek's one-line-per-flow connection log |
| **conn_state** | per-flow verdict: `SF` normal, `S0` no reply, `REJ` rejected |
| **cleartext protocol** | FTP/Telnet/HTTP/SNMPv1-2 — data visible on the wire |
| **flow / CDR analogy** | a connection summary, like a NetFlow record or a call-detail record |

---

## Summary (5 bullets)

- **Two lenses:** Wireshark reads *one packet/stream* in full detail; Zeek summarises *every flow* into structured logs — use the microscope to understand, the satellite to notice.
- **Capture broad, filter narrow:** capture filters (BPF) decide what's saved; display filters decide what you see.
- **conn_state tells the story at a glance:** `SF` normal, `S0`/`REJ` = probes — a wall of them from one source is a scan.
- **Cleartext shows everything, encryption shows only metadata:** you can read an FTP/HTTP password on the wire; for SSH/TLS you see who/when/how-much, not the content.
- **Zeek's logs are SIEM fuel:** compact, queryable, per-connection — the bridge from raw packets to the detections you'll write in Level 3.
