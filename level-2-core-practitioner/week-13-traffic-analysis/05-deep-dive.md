# Week 13 · Traffic analysis — Deep dive

> Optional but recommended. One layer below the lab: how capture and Zeek actually work, the trade-offs, and the AI/ML angle.

## The mechanism underneath

![Wireshark the microscope vs Zeek the satellite](img/wireshark-vs-zeek.svg)

**How a packet gets from the wire to your screen.** The NIC receives a frame; with capture active, the kernel's packet socket (`AF_PACKET` on Linux) delivers a copy to userspace. The clever part is the **BPF — Berkeley Packet Filter**: your *capture filter* (`tcp port 80`) is compiled to tiny bytecode that runs **inside the kernel**, so non-matching packets are dropped before they're ever copied to your tool. That's why capture filters are cheap and display filters aren't — the capture filter saves the copy; the display filter runs in Wireshark *after* everything's already been stored. libpcap writes the survivors to the `.pcap` file; tcpdump just captures, Wireshark/tshark also *decode* each layer with a stack of protocol dissectors.

**How "Follow TCP Stream" works.** A conversation arrives as many packets, possibly out of order. Wireshark uses TCP's **sequence numbers** to sort and reassemble the two byte-streams (client→server and server→client) back into the original payloads — which is how a scattered FTP login becomes a clean `USER admin` / `PASS …`. The handshake you saw in Week 12 is literally the first three packets of that stream.

**Zeek's two layers.** Zeek isn't a packet printer — it's an **event engine plus a script layer**. The event engine runs protocol analyzers that recognise connections and raise *events* (`connection_established`, `http_request`, `dns_request`); scripts (Zeek's own language) handle those events and write the logs. That's why Zeek emits *semantic* logs (`http.log` has methods, URIs, status codes; `dns.log` has queries and answers) rather than raw bytes — it *understood* the protocol, then summarised it.

**Where `conn_state` comes from — the `history` field.** Zeek tracks each connection against TCP's state machine and records a **history string** of what it saw: `S` = SYN, `h` = SYN-ACK, `A` = ACK, `D` = data, `F` = FIN, `R` = RST (lowercase = responder, uppercase = originator). From that it derives `conn_state`: `ShADadFf` → a full, clean session = **`SF`**; just `S` with nothing back = **`S0`**; `S` then a reset = **`REJ`**. So the one-letter verdict you filter on is a compression of the whole TCP lifecycle — and the `history` field lets you see exactly *why* Zeek called it that.

## Trade-offs an architect must weigh

- **Full pcap vs flow logs.** Pcap is complete but enormous and short-lived; Zeek logs are ~1/1000 the size, queryable and long-lived, but can't reconstruct a payload. Real designs keep **Zeek logs long, full pcap short** (a rolling buffer or triggered capture) — breadth cheaply, depth briefly.
- **SPAN vs TAP.** A switch **SPAN/mirror** port is easy but can drop packets under load and reorders; a physical **TAP** is lossless but needs hardware and cabling. On a busy link, a mirror that silently drops frames gives you *false confidence* — you think you're seeing everything and you're not.
- **Capture at scale drops packets.** Userspace can't always keep up; the kernel ring buffer overflows and frames are lost. Monitoring the capture's own drop counters matters — missing packets are missing evidence.
- **The encryption blind spot.** TLS everywhere is good for privacy and bad for payload inspection. Defenders lean harder on **metadata** (volume, timing, destinations, SNI, TLS fingerprints) — which works, but is an arms race, and raises the question of whether to break TLS at a proxy (visibility vs trust and privacy cost). An architect states this trade-off explicitly rather than assuming decryption.

## Further reading

- [Wireshark User's Guide — display filters & Follow Stream](https://www.wireshark.org/docs/wsug_html_chunked/)
- [Zeek docs — logs, and the conn.log fields / conn_state table](https://docs.zeek.org/en/master/logs/conn.html)
- [tcpdump & libpcap / BPF overview](https://www.tcpdump.org/)
- [MITRE ATT&CK — Network Sniffing (T1040) & Exfiltration Over C2 Channel (T1041)](https://attack.mitre.org/techniques/T1040/)

## AI/ML angle

**Defensive ML — the flow log is a feature vector (your NetMind lens).** Every `conn.log` line is already a tidy row of numeric/categorical features: duration, orig/resp bytes, packets, service, state. That's exactly the input an **anomaly detector** wants — and the three suspicious shapes map to three classic ML tasks: **scanning** = fan-out anomaly (distinct-ports-per-source outlier); **beaconing** = *periodicity* detection (regular inter-arrival times — an FFT or autocorrelation over a source→dest flow series catches the rhythm a human misses); **exfiltration** = volume/asymmetry outlier (huge outbound on one flow). This is the same NetFlow-style feature engineering you did on NetMind telemetry, now labelled for security. **Continue last week's habit:** every capture you take becomes labelled training data ("this window = scan", "this = beacon", "this = normal") — by Level 3 that corpus trains and evaluates a real detector, measured against the simple threshold rules so you can show where ML earns its false-positive cost.

**Encrypted-traffic ML — detect without decrypting.** Because metadata survives TLS, models classify malware C2, scanning and exfil from **flow + TLS-fingerprint (JA3/JA4) features alone** — no payload, no decryption, no privacy break. That's an active, hireable area and a clean fit for your data background: it's all feature engineering on connection records.

**AI-augmented SOC — triage the logs, don't trust them.** An LLM is good at turning a pile of Zeek logs into "here are the 5 connections worth a human's attention and why" — clustering flows, explaining a `conn_state`, drafting the pivot into Wireshark. **The guardrail (OWASP LLM Top 10 / agent authorisation):** the packets and logs are *untrusted data* — an attacker can put a string into a URL or a DNS query specifically so your log-reading agent ingests it, so the model must **summarise, never obey** what it reads, and never be wired to act (block an IP, run a capture) on its own. Read-only enrichment; the human authorises the response. Same boundary as Week 12 — the wire is adversarial input, and the automation that reads it has to treat it that way.
